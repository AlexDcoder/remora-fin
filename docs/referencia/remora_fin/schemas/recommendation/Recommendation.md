---
title: Recommendation
---

# Recommendation

`remora_fin.schemas.recommendation.Recommendation`

A single recommendation with evidence and a safe suggested action.

<div class="api-signature">

```python
class remora_fin.schemas.recommendation.Recommendation(id: str, category: RecommendationCategory, service: str, resource_id: str, resource_name: str | None = None, title: str, severity: RecommendationSeverity, confidence: RecommendationConfidence, evidence: list[str] = factory: list, suggested_action: str, estimated_monthly_savings: Decimal | None = None, currency: str = 'USD')
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `id` | `str` | `obrigatório` | Valor usado por esta API no campo `id`. Consulte as notas e os métodos abaixo. |
| `category` | `RecommendationCategory` | `obrigatório` | Valor usado por esta API no campo `category`. Consulte as notas e os métodos abaixo. |
| `service` | `str` | `obrigatório` | Valor usado por esta API no campo `service`. Consulte as notas e os métodos abaixo. |
| `resource_id` | `str` | `obrigatório` | Valor usado por esta API no campo `resource_id`. Consulte as notas e os métodos abaixo. |
| `resource_name` | `str \| None` | `None` | Valor usado por esta API no campo `resource_name`. Consulte as notas e os métodos abaixo. |
| `title` | `str` | `obrigatório` | Valor usado por esta API no campo `title`. Consulte as notas e os métodos abaixo. |
| `severity` | `RecommendationSeverity` | `obrigatório` | Valor usado por esta API no campo `severity`. Consulte as notas e os métodos abaixo. |
| `confidence` | `RecommendationConfidence` | `obrigatório` | Valor usado por esta API no campo `confidence`. Consulte as notas e os métodos abaixo. |
| `evidence` | `list[str]` | `factory: list` | Valor usado por esta API no campo `evidence`. Consulte as notas e os métodos abaixo. |
| `suggested_action` | `str` | `obrigatório` | Valor usado por esta API no campo `suggested_action`. Consulte as notas e os métodos abaixo. |
| `estimated_monthly_savings` | `Decimal \| None` | `None` | Valor usado por esta API no campo `estimated_monthly_savings`. Consulte as notas e os métodos abaixo. |
| `currency` | `str` | `'USD'` | Valor usado por esta API no campo `currency`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.recommendation.Recommendation
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
