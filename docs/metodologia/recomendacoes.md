# Recomendações e eficiência

Recomendações combinam inventário, métricas do CloudWatch, custos, preços e conformidade de tags. O resultado é um backlog investigativo com evidências, confiança, severidade e economia potencial.

O motor é intencionalmente somente leitura: `suggested_action` descreve o próximo passo, mas nenhum método interrompe, redimensiona, exclui ou etiqueta o recurso.

## Etapas

1. listar recursos suportados;
2. obter métricas em uma janela explícita;
3. aplicar regras específicas para EC2, RDS, Lambda, S3 ou tags;
4. estimar impacto quando houver dados suficientes;
5. gerar identificador estável e persistir o estado de revisão local.

## Orquestração e isolamento de falhas

`get_recommendations()` seleciona coletores por serviço e os executa com:

```python
results = await asyncio.gather(
    *(check for _, check in checks),
    return_exceptions=True,
)
```

```mermaid
flowchart LR
    R[Solicitação] --> EC2[Regra EC2]
    R --> RDS[Regra RDS]
    R --> L[Regra Lambda]
    R --> S3[Regra S3]
    R --> TAG[Regra Tags]
    EC2 --> MERGE[Agrega resultados]
    RDS --> MERGE
    L --> MERGE
    S3 --> MERGE
    TAG --> MERGE
    MERGE --> SORT[Ordena e totaliza]
```

**Por que concorrência:** inventário, CloudWatch, Pricing e governança são fontes independentes. Executá-las em paralelo reduz a latência total.

**Por que `return_exceptions=True`:** indisponibilidade de RDS não deve apagar uma recomendação EC2 válida. Falhas são convertidas em textos de `partial_failures`, que o consumidor precisa exibir ou registrar.

Se `services=None`, todas as regras são avaliadas. A regra de tags usa por padrão `Environment`, `Project` e `Owner`; uma lista explícita substitui esses nomes.

## Identidade, ordenação e severidade

O ID é composto por `categoria:serviço:recurso:regra`, normalizado para minúsculas, passado por SHA-256 e truncado para 16 caracteres.

**Por que:** o mesmo achado recebe ID estável entre execuções sem expor o ARN inteiro como chave local. **Trade-off:** truncar reduz o tamanho, mas também reduz o espaço de hashes; colisões são improváveis, não matematicamente impossíveis.

A severidade por economia é:

| Economia mensal estimada | Severidade |
|---:|---|
| desconhecida | `medium` |
| USD 100 ou mais | `high` |
| de USD 25 até menos de USD 100 | `medium` |
| menos de USD 25 | `low` |

A ordenação prioriza economia decrescente, depois severidade, serviço e recurso. Recomendações sem economia entram como zero.

## Regras implementadas

### EC2 com baixa CPU

Um achado é criado somente quando todas as condições são verdadeiras:

- instância está `running`;
- existem pelo menos três datapoints;
- CPU média é menor que 10%;
- p95 de CPU é menor que 20%.

Economia estimada:

```text
preço on-demand por hora × 730 horas × 0,50
```

O fator de 50% representa uma hipótese conservadora de rightsizing parcial, não desligamento integral. O preço é de lista on-demand; Savings Plans, Reserved Instances, licenças e descontos privados não entram no cálculo.

**Por que média e p95:** média baixa sozinha pode esconder picos. Exigir p95 abaixo de 20% reduz falsos positivos para cargas esporádicas.

### RDS com baixa utilização

Além das condições de CPU da regra EC2, RDS exige:

- status `available`;
- pelo menos três pontos de `DatabaseConnections`;
- média de conexões menor que 1.

**Por que conexões:** CPU baixa não prova banco ocioso; conexões fornecem segunda evidência. Ainda assim, réplicas de leitura, failover, batch mensal e requisitos de memória podem justificar a instância.

### Lambda sem invocação

A função recebe recomendação somente se CloudWatch retornar datapoints e `total == 0` na janela. Ausência de datapoints não gera achado.

**Por que:** “sem telemetria” pode ser erro de permissão, região ou dimensão; não deve ser convertido em “zero uso”. A recomendação é `low` e pede confirmação de sazonalidade ou acionamento por evento.

### S3 sem lifecycle

O bucket precisa ter pelo menos 90 dias e não possuir regras em `get_bucket_lifecycle_configuration()`.

- `NoSuchLifecycleConfiguration` e `NoSuchLifecycle` confirmam ausência;
- outros erros fazem a regra ignorar o bucket;
- a regra não inspeciona tamanho, classes atuais nem padrão de acesso.

**Por que idade mínima:** evita recomendar lifecycle para buckets recém-criados antes de existir histórico operacional. **Trade-off:** bucket antigo e vazio ainda recebe recomendação; o achado pede revisão, não aplicação automática.

### Tags obrigatórias

`GovernanceService` fornece recursos e `missing_tags`. Cada recurso com lista não vazia vira recomendação de governança com confiança alta.

**Limite:** a regra verifica presença da chave, não semântica ou formato do valor.

## Economia potencial

Economia é estimativa, não custo realizado. Ela pode depender de preço de lista, horas observadas e hipótese de desligamento ou mudança de tamanho. Não deve ser somada entre recomendações sobre o mesmo recurso sem deduplicação.

`RecommendationSummary.total_estimated_monthly_savings` soma todos os valores conhecidos e trata `None` como zero. O total não aplica correção por compromissos, sobreposição de ações ou dependências entre recursos.

## Eficiência unitária

As análises de unit economics relacionam custo ou capacidade consumida a uma unidade técnica observável. Exemplos incluem custo por invocação e utilização média de CPU. A unidade, a janela e a fonte precisam acompanhar o indicador.

### EC2

`UnitEconomicsService.get_ec2_efficiency()` usa:

```text
fração de desperdício = max(0, 100 − 2 × CPU média) / 100
economia na janela = preço/hora × 24 × dias × fração de desperdício
```

Exemplo: CPU média de 20% resulta em fração heurística de 60%. Isso não equivale a uma recomendação de reduzir 60% da capacidade; é um ranking relativo.

### RDS

A regra usa a mesma curva. Quando CPU é exatamente zero, adota 80% em vez de 100%, evitando estimar eliminação integral. `is_underutilized` é verdadeiro abaixo de 10% quando há telemetria.

### Lambda

O custo estimado por invocação é:

```text
(memória em GB × duração média em segundos × preço GB-segundo) + preço por request
```

Na ausência de preço, o código usa fallbacks `0.0000166667` para duração e `0.0000002` para request. Uma função é marcada eficiente quando duração média é menor que 100 ms e erros observados são menores que 10.

### S3

O método atual lista bucket, criação e preço Standard por GB; ele não consulta bytes armazenados nem calcula custo por bucket. Portanto, funciona como inventário de benchmark, não análise completa de eficiência.

!!! note "Duas heurísticas diferentes"
    `MetricSummary.is_underutilized` usa CPU média abaixo de 5%. A regra de recomendação EC2 usa média abaixo de 10% **e** p95 abaixo de 20%. A análise de RDS usa média abaixo de 10%. Esses valores pertencem a contextos diferentes e não devem ser tratados como um único threshold global.

!!! warning "Ausência de métricas"
    Falta de amostras, dimensão incorreta ou atraso do CloudWatch não prova inatividade. Nesses casos, a recomendação deve ser omitida ou marcada com confiança insuficiente.

`MetricsService` solicita pontos horários (`period=3600`) e calcula p95 selecionando o item na posição `int(n × 0.95)` da lista ordenada. É um percentil discreto sem interpolação. Com poucas amostras, seu valor pode coincidir com o máximo; por isso o motor exige no mínimo três, embora janelas longas sejam preferíveis.

## Ciclo de decisão

Os estados `new`, `reviewing`, `accepted`, `rejected`, `implemented` e `ignored` representam decisões locais. Mudar o estado não altera o recurso AWS.

`FinOpsLocalStore.update_recommendation()` preserva `first_seen`, atualiza `last_seen` e mantém owner/note antigos quando novos valores são `None`. Isso separa o achado técnico da decisão humana e permite revisar a recomendação sem modificar sua evidência original.

## Executando pela linha de comando

```powershell
# Todas as regras
uv run remora-fin recommendations --days 14

# Somente EC2 e RDS
uv run remora-fin recommendations `
  --days 30 `
  --service ec2 rds `
  --severity high

# Exportar backlog auditável
uv run remora-fin recommendations `
  --format markdown `
  --output reports/recomendacoes.md

# Registrar revisão local
uv run remora-fin recommendations `
  --update-id 0123456789abcdef `
  --state reviewing `
  --owner plataforma
```

Use `partial_failures` na saída JSON para conferir fontes que não responderam. Veja o [guia da CLI](../guia/linha-de-comando.md#recomendacoes).

Veja [`RecommendationService`](../referencia/remora_fin/services/recommendation_service/RecommendationService.md), [`UnitEconomicsService`](../referencia/remora_fin/services/unit_economics_service/UnitEconomicsService.md) e o schema [`Recommendation`](../referencia/remora_fin/schemas/recommendation/Recommendation.md).

