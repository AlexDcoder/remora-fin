---
title: Anomaly
---

# Anomaly

`remora_fin.schemas.anomaly.Anomaly`

Normalized Cost Explorer anomaly with evidence and classification.

<div class="api-signature">

```python
class remora_fin.schemas.anomaly.Anomaly(id: str, monitor_arn: str, start_date: date, end_date: date | None = None, dimension_value: str, root_causes: list[AnomalyRootCause] = factory: list, score: AnomalyScore, impact: AnomalyImpact, feedback: AnomalyFeedback | None = None, severity: AnomalySeverity, anomaly_type: AnomalyType = AnomalyType.UNKNOWN, is_recurring: bool = False)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `id` | `str` | `obrigatório` | Non-empty AWS anomaly identifier. |
| `monitor_arn` | `str` | `obrigatório` | ARN of the Cost Anomaly monitor that detected the event. |
| `start_date` | `date` | `obrigatório` | First date in the anomaly window. |
| `end_date` | `date \| None` | `None` | Last known date, or ``None`` while the event is open. |
| `dimension_value` | `str` | `obrigatório` | Primary dimension value reported by AWS. |
| `root_causes` | `list[AnomalyRootCause]` | `factory: list` | Ranked evidence dimensions; may be empty. |
| `score` | `AnomalyScore` | `obrigatório` | Current and maximum AWS anomaly scores. |
| `impact` | `AnomalyImpact` | `obrigatório` | Actual, expected, and impact amounts. |
| `feedback` | `AnomalyFeedback \| None` | `None` | Operator feedback sent to AWS, if any. |
| `severity` | `AnomalySeverity` | `obrigatório` | Operational severity used by Remora-Fin. |
| `anomaly_type` | `AnomalyType` | `AnomalyType.UNKNOWN` | Behavioral classification; defaults to ``UNKNOWN``. |
| `is_recurring` | `bool` | `False` | Whether equivalent evidence was observed repeatedly. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.anomaly.Anomaly
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
