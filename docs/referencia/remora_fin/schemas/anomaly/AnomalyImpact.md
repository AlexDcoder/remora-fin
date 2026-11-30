---
title: AnomalyImpact
---

# AnomalyImpact

`remora_fin.schemas.anomaly.AnomalyImpact`

Observed and expected financial values for an anomaly.

<div class="api-signature">

```python
class remora_fin.schemas.anomaly.AnomalyImpact(max_impact: Decimal = Decimal('0'), total_impact: Decimal = Decimal('0'), total_actual_spend: Decimal = Decimal('0'), total_expected_spend: Decimal = Decimal('0'), total_impact_percentage: float = 0.0)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `max_impact` | `Decimal` | `Decimal('0')` | Highest impact observed in a single interval. |
| `total_impact` | `Decimal` | `Decimal('0')` | Accumulated impact reported by AWS. |
| `total_actual_spend` | `Decimal` | `Decimal('0')` | Actual spend during the anomaly window. |
| `total_expected_spend` | `Decimal` | `Decimal('0')` | Baseline spend expected by the AWS model. |
| `total_impact_percentage` | `float` | `0.0` | Non-negative percentage impact reported by AWS. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.anomaly.AnomalyImpact
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
