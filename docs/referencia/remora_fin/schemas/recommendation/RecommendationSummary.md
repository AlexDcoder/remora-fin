---
title: RecommendationSummary
---

# RecommendationSummary

`remora_fin.schemas.recommendation.RecommendationSummary`

Ranked recommendation result for one analysis window.

<div class="api-signature">

```python
class remora_fin.schemas.recommendation.RecommendationSummary(analysis_days: int, recommendations: list[Recommendation] = factory: list, total_estimated_monthly_savings: Decimal = Decimal('0'), partial_failures: list[str] = factory: list)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `analysis_days` | `int` | `obrigatório` | Valor usado por esta API no campo `analysis_days`. Consulte as notas e os métodos abaixo. |
| `recommendations` | `list[Recommendation]` | `factory: list` | Valor usado por esta API no campo `recommendations`. Consulte as notas e os métodos abaixo. |
| `total_estimated_monthly_savings` | `Decimal` | `Decimal('0')` | Valor usado por esta API no campo `total_estimated_monthly_savings`. Consulte as notas e os métodos abaixo. |
| `partial_failures` | `list[str]` | `factory: list` | Valor usado por esta API no campo `partial_failures`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.recommendation.RecommendationSummary
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
