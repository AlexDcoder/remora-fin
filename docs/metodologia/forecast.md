# Forecast

O Remora-Fin oferece previsão nativa do AWS Cost Explorer e uma estratégia local de média móvel. O modelo usado deve acompanhar o resultado.

O módulo aplica o padrão Strategy: `ForecastStrategy` define o contrato, `AWSCostExplorerNativeForecast` usa a AWS e `MovingAverageForecast` implementa o fallback local. `ForecastResult.model_used` registra qual caminho produziu os pontos.

```mermaid
flowchart TD
    C[Solicitação] --> AWS[AWS Cost Explorer]
    AWS -->|sucesso| N[ForecastResult / AWS_NATIVE_ARIMA]
    AWS -->|exceção no caminho síncrono| H[60 dias de histórico]
    H --> MA[Média móvel de 7 pontos]
    MA --> L[ForecastResult / MOVING_AVERAGE]
```

## Forecast nativo

A previsão da AWS fornece média e intervalo de confiança para o período solicitado. É a estratégia preferida quando a conta possui histórico suficiente e a API retorna dados válidos.

### Caminho assíncrono usado pela CLI

`forecast_cmd()` tenta primeiro `get_aws_native_forecast_async()`. O método envia:

```python
await ce.get_cost_forecast(
    TimePeriod={"Start": start.isoformat(), "End": end.isoformat()},
    Metric=metric.name,
    Granularity=granularity,
)
```

`metric.name` produz os identificadores esperados pela API, como `UNBLENDED_COST`; o schema mantém o valor de apresentação, como `UnblendedCost`. A resposta é ordenada por data e mapeada assim:

- `MeanValue` → `predicted_cost`;
- `PredictionIntervalLowerBound` → `lower_bound`;
- `PredictionIntervalUpperBound` → `upper_bound`.

O resultado é armazenado em cache por início, fim, métrica e granularidade.

**Por que preferir a AWS:** o provedor já possui o histórico consolidado de billing e executa seu modelo sem transferir a série completa. O Remora-Fin preserva os intervalos retornados em vez de simular a precisão do modelo nativo.

### Caminho síncrono e agrupamento

`get_aws_native_forecast()` busca 90 dias de tendência para preencher `actual_period` e aceita `group_by_type`/`group_by_key`. A estratégia passa esses valores como `GroupBy` somente quando ambos existem.

**Efeito:** o caminho assíncrono atual não expõe agrupamento. Na CLI, argumentos de group-by são usados apenas se a tentativa assíncrona falhar e o fluxo cair em `get_forecast()`.

## Média móvel

Para janela (w), a estimativa do próximo ponto usa a média dos últimos valores observados:

<math xmlns="http://www.w3.org/1998/Math/MathML" display="block" aria-label="C estimado em t mais 1 é igual a 1 sobre w vezes o somatório de C t menos i, para i de 0 até w menos 1">
  <mrow>
    <mover accent="true">
      <msub><mi>C</mi><mrow><mi>t</mi><mo>+</mo><mn>1</mn></mrow></msub>
      <mo>ˆ</mo>
    </mover>
    <mo>=</mo>
    <mfrac><mn>1</mn><mi>w</mi></mfrac>
    <munderover>
      <mo>∑</mo>
      <mrow><mi>i</mi><mo>=</mo><mn>0</mn></mrow>
      <mrow><mi>w</mi><mo>−</mo><mn>1</mn></mrow>
    </munderover>
    <msub><mi>C</mi><mrow><mi>t</mi><mo>−</mo><mi>i</mi></mrow></msub>
  </mrow>
</math>

Esse modelo é simples e interpretável, mas reage lentamente a mudanças estruturais e não modela sazonalidade complexa.

### Implementação exata do fallback

Quando o caminho síncrono nativo lança exceção, `get_forecast()`:

1. solicita 60 dias anteriores por `CostService.get_daily_trend()`;
2. monta DataFrame com `date` e `cost`;
3. ordena por data;
4. calcula `rolling_mean(window_size=7)`;
5. usa **o último valor** da média móvel como previsão constante para todas as datas futuras.

```python
ma = df.select(pl.col(cost_col).rolling_mean(window_size=7))
avg_cost = ma[-1][cost_col].item() or Decimal("0")
```

**Por que este fallback:** ele é barato, determinístico, não adiciona dependência estatística e fornece resposta quando a API nativa está indisponível. É adequado como continuidade operacional, não como substituto equivalente ao modelo da AWS.

**Trade-offs do código atual:** 

- menos de sete pontos podem resultar em média ausente, convertida para zero;
- todos os dias futuros recebem o mesmo valor;
- tendência e sazonalidade não são extrapoladas;
- a quantidade local de pontos usa `(end - start).days + 1`, portanto inclui as duas extremidades, enquanto APIs AWS costumam tratar o fim como exclusivo.

O fallback lança `ValueError` quando o histórico está completamente vazio. Assim, indisponibilidade da AWS combinada com falta de histórico continua sendo falha explícita.

## Intervalo de confiança local

`get_forecast_with_confidence()` começa com o forecast nativo, coleta 90 dias de custos e calcula desvio-padrão amostral. Para cada previsão:

```text
margem = z × desvio-padrão histórico
limite inferior = máximo(0, previsão − margem)
limite superior = previsão + margem
```

- `z = 1,96` quando `confidence_level >= 0.95`;
- `z = 1,645` para qualquer valor menor.

**Por que limitar o inferior a zero:** schemas de custo não representam gasto negativo previsto. **Trade-off:** os valores de `z` são aproximações para 95% e 90%; solicitar 80%, 92% ou 99% não escolhe o quantil estatístico correspondente. Além disso, a margem usa variabilidade absoluta histórica e não erro residual do modelo.

## Cenários e comparação

Cenários otimista, base e pessimista são variações analíticas, não garantias. A comparação entre previsto e realizado usa períodos equivalentes; a variância percentual só é significativa com uma base diferente de zero.

### Cenários

`scenario_analysis()` multiplica cada ponto por `1 + pct_change`. A CLI usa:

| Cenário | Variação |
|---|---:|
| optimistic | −10% |
| baseline | 0% |
| pessimistic | +15% |

O cenário preserva período, métrica, granularidade e modelo, mas reconstrói os pontos apenas com data, custo previsto e `is_predicted`. Intervalos, confiança e agrupamentos não são copiados.

**Por que multiplicadores simples:** tornam a hipótese legível e auditável. **Trade-off:** não modelam comportamento diferente por serviço, sazonalidade ou elasticidade; são análise “e se”, não novos forecasts independentes.

### Comparação com realizado

`compare_actual_vs_predicted()` cria mapas por data e avalia somente a interseção entre datas previstas e realizadas. Para cada data:

- erro assinado = previsto − realizado;
- MAE = média do erro absoluto;
- RMSE = raiz da média dos erros quadráticos;
- bias = média dos erros assinados;
- MAPE inclui percentual somente quando o realizado é diferente de zero;
- contagens registram períodos superestimados e subestimados.

Quando não há datas em comum, o método retorna métricas zeradas em vez de comparar períodos incompatíveis.

!!! note "MAPE com realizado zero"
    O ponto com realizado zero não entra em `pct_errors`, mas o divisor usado é a quantidade total de datas comuns. Na prática, ele contribui como zero para a média percentual. Essa é uma característica do código atual e deve ser considerada em séries com muitos dias zerados.

## Limitações

- previsões dependem da qualidade e extensão do histórico;
- compromissos, créditos e eventos futuros desconhecidos podem alterar o realizado;
- intervalos de confiança expressam incerteza do modelo, não limite contratual;
- resultados de modelos ou granularidades diferentes não devem ser somados diretamente.

- o nome `AWS_NATIVE_ARIMA` identifica o forecast nativo no schema; o Remora-Fin não treina nem inspeciona internamente o modelo da AWS;
- `LINEAR_REGRESSION`, `SEASONAL_DECOMPOSITION` e `EXPONENTIAL_SMOOTHING` existem no enum, mas não possuem estratégia implementada neste módulo;
- a CLI exibe somente os primeiros 15 pontos, embora o `ForecastResult` retenha a série completa.

## Executando pela linha de comando

```powershell
# Horizonte diário de 30 dias
uv run remora-fin forecast --days 30

# Métrica amortizada e cenários
uv run remora-fin forecast `
  --days 60 `
  --metric AmortizedCost `
  --granularity DAILY `
  --scenarios

# Período mensal explícito
uv run remora-fin forecast `
  --start 2026-12-01 `
  --end 2027-03-01 `
  --granularity MONTHLY
```

O início padrão é amanhã. Para verificar todas as escolhas aceitas pela versão instalada, execute `uv run remora-fin forecast --help`.

Veja as estratégias e parâmetros em [`ForecastService`](../referencia/remora_fin/services/forecast_service/ForecastService.md).

