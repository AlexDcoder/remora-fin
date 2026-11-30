# Schemas e validação

Os schemas Pydantic são contratos de fronteira: convertem respostas externas, rejeitam estados inválidos e oferecem propriedades calculadas. A maioria usa `ConfigDict(frozen=True)`, portanto uma instância validada não deve ser alterada diretamente.

## Ciclo de dados

```mermaid
flowchart LR
    RAW[dict da AWS] --> MV[model_validate]
    MV --> MODEL[Schema imutável]
    MODEL --> CF[computed_field]
    MODEL --> DUMP[model_dump / model_dump_json]
    DUMP --> CACHE[(Cache)]
    DUMP --> REPORT[Relatório]
```

## Schemas de custo

| Classe | Campos obrigatórios | Campos com padrão | Propriedades calculadas |
|---|---|---|---|
| `DateRange` | `start`, `end` | — | — |
| `CostEntry` | `date`, `service`, `linked_account` | custos `0`, `currency="USD"` | — |
| `CostSummary` | totais, extremos, serviço principal e contagens | `top_account=None` | `peak_to_average_ratio` |
| `CostGroup` | `key`, `cost`, `percentage` | `label=None`, `usage_quantity=0` | — |
| `CostBreakdown` | `period`, `granularity` | métrica, listas e resumo | `total_cost` |
| `CostTrendPoint` | `date`, `cost` | `usage=0` | — |
| `CostTrend` | período, granularidade, métrica e pontos | — | `trend_direction` |

### Alias e precisão monetária

`CostEntry.account` aceita a chave externa `linked_account`. Valores monetários usam `Decimal`; pequenas diferenças negativas entre `-0.0001` e zero são normalizadas para zero para absorver ruído de arredondamento.

```python
from datetime import date
from decimal import Decimal

from remora_fin.schemas import CostEntry

entry = CostEntry.model_validate(
    {
        "date": date(2026, 10, 1),
        "service": "Amazon Elastic Compute Cloud",
        "linked_account": "123456789012",
        "unblended_cost": "42.35",
    }
)

assert entry.account == "123456789012"
assert entry.unblended_cost == Decimal("42.35")
```

## Schemas de anomalia

```mermaid
classDiagram
    class AnomalyReport {
      +total_anomalies: int
      +anomalies: list~Anomaly~
      +net_financial_impact: Decimal
    }
    class Anomaly {
      +id: str
      +severity: AnomalySeverity
      +root_causes: list~AnomalyRootCause~
      +score: AnomalyScore
      +impact: AnomalyImpact
      +variance_percentage: float
      +top_root_cause: str|None
    }
    class AnomalyImpact
    class AnomalyScore
    class AnomalyRootCause
    AnomalyReport "1" o-- "0..*" Anomaly
    Anomaly --> AnomalyImpact
    Anomaly --> AnomalyScore
    Anomaly "1" o-- "0..*" AnomalyRootCause
```

`variance_percentage` compara gasto real e esperado. Se o esperado for zero, retorna `0.0` para evitar divisão inválida. `top_root_cause` retorna o serviço com maior contribuição ou `None` quando a AWS não informou causas.

## Schemas de forecast

| Classe | Papel | Restrições relevantes |
|---|---|---|
| `ForecastPoint` | Uma previsão em uma data | custo e uso não negativos; confiança entre 0 e 1 |
| `ForecastResult` | Série e metadados do modelo | `predictions` obrigatório; métrica e modelo têm padrões |
| `VarianceAnalysis` | Erros agregados | MAE, MAPE e RMSE não negativos |
| `ForecastComparison` | Previsto versus realizado | `actuals_total >= 0` |

```python
from datetime import date
from decimal import Decimal

from remora_fin.schemas import DateRange, ForecastPoint, ForecastResult

result = ForecastResult(
    forecast_period=DateRange(start=date(2026, 11, 1), end=date(2026, 11, 3)),
    predictions=[
        ForecastPoint(date=date(2026, 11, 1), predicted_cost=Decimal("10.20")),
        ForecastPoint(date=date(2026, 11, 2), predicted_cost=Decimal("11.30")),
    ],
)

assert result.total_predicted_cost == Decimal("21.50")
assert result.prediction_count == 2
```

## Cópias controladas

Como os modelos são congelados, use `model_copy(update=...)` para representar uma nova versão:

```python
filtered = result.model_copy(
    update={"predictions": result.predictions[:1]}
)
```

Isso evita que cache, UI e relatório observem mutações inesperadas no mesmo objeto. Veja a [referência de schemas](../referencia/remora_fin/schemas/index.md).

