---
title: RecommendationService
---

# RecommendationService

`remora_fin.services.recommendation_service.RecommendationService`

Create ranked recommendations without changing AWS resources.

<div class="api-signature">

```python
class remora_fin.services.recommendation_service.RecommendationService(session: AWSSession | None = None, inventory: InventoryService | None = None, pricing: PricingService | None = None, metrics: MetricsService | None = None, governance: GovernanceService | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession \| None` | `None` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |
| `inventory` | `InventoryService \| None` | `None` | Valor usado por esta API no campo `inventory`. Consulte as notas e os métodos abaixo. |
| `pricing` | `PricingService \| None` | `None` | Valor usado por esta API no campo `pricing`. Consulte as notas e os métodos abaixo. |
| `metrics` | `MetricsService \| None` | `None` | Valor usado por esta API no campo `metrics`. Consulte as notas e os métodos abaixo. |
| `governance` | `GovernanceService \| None` | `None` | Valor usado por esta API no campo `governance`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.services.recommendation_service.RecommendationService
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
