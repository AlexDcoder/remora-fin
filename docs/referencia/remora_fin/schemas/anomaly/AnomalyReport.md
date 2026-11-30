---
title: AnomalyReport
---

# AnomalyReport

`remora_fin.schemas.anomaly.AnomalyReport`

Aggregated anomaly result for one analysis window.

<div class="api-signature">

```python
class remora_fin.schemas.anomaly.AnomalyReport(total_anomalies: int, by_severity: dict[AnomalySeverity, int] = factory: dict, by_type: dict[AnomalyType, int] = factory: dict, total_actual_impact: Decimal = Decimal('0'), total_expected_without_anomalies: Decimal = Decimal('0'), anomalies: list[Anomaly] = factory: list, generated_at: datetime = factory: datetime.now)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `total_anomalies` | `int` | `obrigatório` | Number of events in ``anomalies``. |
| `by_severity` | `dict[AnomalySeverity, int]` | `factory: dict` | Counts grouped by :class:`AnomalySeverity`. |
| `by_type` | `dict[AnomalyType, int]` | `factory: dict` | Counts grouped by :class:`AnomalyType`. |
| `total_actual_impact` | `Decimal` | `Decimal('0')` | Aggregated actual financial impact. |
| `total_expected_without_anomalies` | `Decimal` | `Decimal('0')` | Aggregated baseline without anomalies. |
| `anomalies` | `list[Anomaly]` | `factory: list` | Individual normalized events. |
| `generated_at` | `datetime` | `factory: datetime.now` | Local timestamp at which the report was assembled. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.anomaly.AnomalyReport
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
