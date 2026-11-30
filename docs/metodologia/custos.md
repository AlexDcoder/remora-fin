# Custos e alocação

## Fonte e período

Custos são obtidos principalmente pelo AWS Cost Explorer. O intervalo segue a convenção da API: início inclusivo e fim exclusivo. A granularidade pode ser diária ou mensal, e a métrica deve permanecer explícita (`UnblendedCost`, por exemplo).

## Agregação

Para um conjunto de entradas <math aria-label="C subscrito i"><msub><mi>C</mi><mi>i</mi></msub></math>, o custo total é:

<math xmlns="http://www.w3.org/1998/Math/MathML" display="block" aria-label="C total é igual ao somatório de C i, para i de 1 até n">
  <mrow>
    <msub><mi>C</mi><mtext>total</mtext></msub>
    <mo>=</mo>
    <munderover>
      <mo>∑</mo>
      <mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow>
      <mi>n</mi>
    </munderover>
    <msub><mi>C</mi><mi>i</mi></msub>
  </mrow>
</math>

O percentual de um grupo (g) é calculado apenas quando o total é positivo:

<math xmlns="http://www.w3.org/1998/Math/MathML" display="block" aria-label="Participação do grupo g é igual ao custo do grupo dividido pelo custo total, multiplicado por 100">
  <mrow>
    <msub><mtext>participação</mtext><mi>g</mi></msub>
    <mo>=</mo>
    <mfrac>
      <msub><mi>C</mi><mi>g</mi></msub>
      <msub><mi>C</mi><mtext>total</mtext></msub>
    </mfrac>
    <mo>×</mo>
    <mn>100</mn>
  </mrow>
</math>

Breakdowns preservam chave, valor, unidade, período e dimensão de agrupamento. Tendências mantêm a ordem temporal e comparam pontos equivalentes.

## Fluxo implementado

```mermaid
flowchart LR
    P[Parâmetros] --> B[CostQueryBuilder]
    B --> Q[Consulta Cost Explorer]
    Q --> PG[Paginação]
    PG --> DF[Polars DataFrame]
    DF --> AGG[Agregação]
    AGG --> SC[Schema Pydantic]
```

1. `CostQueryBuilder` valida período, granularidade, métrica, filtros e agrupamentos;
2. `CostService._get_data_async()` tenta recuperar um Parquet contextualizado por conta, perfil e região;
3. `_fetch_all_pages_async()` consulta `get_cost_and_usage` até terminar `NextPageToken`;
4. `_parse_results()` converte cada página em linhas Polars com data, serviço, conta, métricas e uso;
5. o método público agrega o DataFrame e cria `CostSummary`, `CostBreakdown` ou `CostTrend`.

### Por que existe um builder

O payload do Cost Explorer muda de estrutura conforme dimensão, tag, cost category e quantidade de filtros. O builder centraliza regras que, se fossem repetidas nos comandos, poderiam divergir:

```python
query = (
    CostQueryBuilder()
    .with_time_period(start, end)
    .with_metric("AmortizedCost")
    .with_filter("REGION", "sa-east-1")
    .with_group_by("DIMENSION", "SERVICE")
    .build()
)
```

- sem `with_time_period()`, `build()` lança `ValueError`;
- granularidade aceita somente os valores definidos em `VALID_GRANULARITIES`;
- métricas são verificadas contra `VALID_METRICS`;
- uma chave conhecida de `DIMENSION_KEYS` vira filtro `Dimensions`; qualquer outra chave é interpretada como tag;
- múltiplos filtros são combinados com `And`, não `Or`.

**Por que:** validação antecipada impede enviar combinações obviamente inválidas à AWS e torna o formato da consulta determinístico, o que também estabiliza a chave de cache.

## Normalização das respostas

`_parse_results()` distingue dois formatos:

| Resposta AWS | Comportamento |
|---|---|
| contém `Groups` | cria uma linha por grupo e por período |
| contém apenas `Total` | cria uma linha sintética com `service="Total"` |

As métricas ausentes são convertidas para `Decimal("0")`. Nomes longos de serviços passam por `normalize_service_name()`, por exemplo “Amazon Elastic Compute Cloud” para `EC2`. O nome bruto continua em `service_raw` no DataFrame interno.

**Por que usar Polars:** o serviço precisa agrupar e ordenar séries potencialmente grandes. O DataFrame concentra essas operações e pode ser persistido diretamente em Parquet sem transformar cada linha em objeto Python durante a etapa intermediária.

**Trade-off:** o parser posiciona a primeira chave do grupo como serviço e a segunda como conta. Isso corresponde ao breakdown por serviço usado no fluxo principal. Consultas com outra ordem ou apenas `LINKED_ACCOUNT` exigem atenção, pois o significado posicional das chaves pode não corresponder a esses nomes internos.

## Cálculos realizados no código

### Resumo

`_summarize_df()` calcula:

- `total_cost`: soma de `unblended_cost` de todas as linhas;
- `daily_average`: média dos totais agrupados por data;
- `max_daily_cost` e `min_daily_cost`: extremos dos totais diários;
- `top_service`: serviço de maior soma, excluindo a linha sintética `Total`;
- quantidade de serviços e contas distintas.

O resumo usa sempre `unblended_cost`. Em um breakdown solicitado com outra métrica, os grupos refletem a métrica escolhida, enquanto `summary` continua sendo obtido por `get_total_cost_async()` e representa custo não combinado. Esse é um efeito importante do código atual e deve ser considerado ao comparar `summary.total_cost` com a soma dos grupos.

### Breakdown por serviço

`get_cost_by_service_async()` agrupa pelo serviço, soma a coluna correspondente à métrica e ordena do maior para o menor. O percentual passa por `_calculate_percentage()`, que:

- retorna zero quando valor ou total é zero;
- limita resultados abaixo de zero a zero;
- limita resultados acima de 100 a 100.

**Por que limitar:** o schema `CostGroup` exige percentuais entre 0 e 100. O clamp protege a camada de apresentação contra dados negativos, ajustes ou pequenas inconsistências numéricas.

**Trade-off:** créditos e refunds negativos não aparecem como participação negativa. Para reconciliação contábil, consulte as entradas e a métrica bruta em vez de depender somente do percentual.

### Tendência diária

`get_daily_trend_async()` faz uma consulta sem agrupamento, recebe linhas `Total`, seleciona a coluna pela métrica e ordena por data. Isso evita somar grupos novamente e reduz risco de dupla contagem.

## Cache e comportamento de falha

Antes de reutilizar um DataFrame, `_get_data_async()` tenta somar `unblended_cost` e exige resultado não negativo. Cache ausente, vazio ou inválido provoca nova consulta.

Se a coleta AWS falhar após os retries, o serviço registra erro e retorna DataFrame vazio. Os métodos públicos ainda retornam schemas válidos com listas vazias e valores zero.

**Por que:** consumidores não precisam tratar `None` para todo relatório. **Trade-off:** sem observar logs, “falha de coleta” pode parecer “nenhum custo”. Processos financeiros devem validar credenciais, acesso ao billing e presença de pontos antes de aprovar um resultado vazio.

## Alocação e showback

A alocação padrão agrupa custos por serviço. Conta, região e tags podem ser usadas quando a dimensão está disponível e, no caso de tags, ativada como cost allocation tag na AWS.

!!! warning "Não alocado"
    Recursos sem tag, créditos, impostos, suporte e cobranças compartilhadas podem exigir uma regra organizacional própria. O Remora-Fin deve exibi-los de forma transparente, não redistribuí-los silenciosamente.

`FinOpsLocalStore.allocate_by_service()` recebe pares `(serviço, custo)` já agregados. Ele calcula o percentual com `Decimal`, arredonda para duas casas e marca como não atribuída qualquer chave vazia, usando o rótulo `Unallocated`.

**Por que não redistribuir automaticamente:** uma regra proporcional esconderia a origem do custo compartilhado e imporia uma decisão contábil que varia por organização. O código preserva a lacuna para que a política seja aplicada explicitamente fora do coletor.

## Executando pela linha de comando

```powershell
# Breakdown amortizado dos últimos 30 dias
uv run remora-fin report `
  --type breakdown `
  --days 30 `
  --metric AmortizedCost `
  --format markdown `
  --output reports/breakdown-amortizado.md

# Tendência de 90 dias
uv run remora-fin report `
  --type trend `
  --days 90 `
  --format csv `
  --output reports/tendencia.csv

# Showback por serviço
uv run remora-fin allocation --days 30
```

Use `uv run remora-fin profile` antes da coleta para confirmar conta e região. Veja mais combinações no [guia de linha de comando](../guia/linha-de-comando.md#relatorios-de-custo).

## Limitações

- dados recentes do Cost Explorer podem sofrer atraso ou ajuste;
- arredondamento deve ocorrer na apresentação, não durante as somas;
- moeda e métrica não devem ser combinadas sem normalização;
- cache melhora desempenho, mas pode não refletir uma atualização recém-processada pela AWS.

Consulte [`CostService`](../referencia/remora_fin/services/cost_service/CostService.md) e [`CostQueryBuilder`](../referencia/remora_fin/services/cost_service/CostQueryBuilder.md) para os parâmetros disponíveis.

