---
title: DashboardService
---

# DashboardService

`remora_fin.services.dashboard_service.DashboardService`

Orchestrates multiple services to provide high-agility dashboard data.

<div class="api-signature">

```python
class remora_fin.services.dashboard_service.DashboardService(session: AWSSession | None = None, cache: CacheService | None = None, cost_service: CostService | None = None, anomaly_service: AnomalyService | None = None, inventory_service: InventoryService | None = None, governance_service: GovernanceService | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession \| None` | `None` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |
| `cache` | `CacheService \| None` | `None` | Serviço de cache opcional. Quando `None`, usa a configuração padrão do projeto. |
| `cost_service` | `CostService \| None` | `None` | Valor usado por esta API no campo `cost_service`. Consulte as notas e os métodos abaixo. |
| `anomaly_service` | `AnomalyService \| None` | `None` | Valor usado por esta API no campo `anomaly_service`. Consulte as notas e os métodos abaixo. |
| `inventory_service` | `InventoryService \| None` | `None` | Valor usado por esta API no campo `inventory_service`. Consulte as notas e os métodos abaixo. |
| `governance_service` | `GovernanceService \| None` | `None` | Valor usado por esta API no campo `governance_service`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.services.dashboard_service.DashboardService
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
