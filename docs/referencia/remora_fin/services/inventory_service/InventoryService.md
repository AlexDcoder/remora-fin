---
title: InventoryService
---

# InventoryService

`remora_fin.services.inventory_service.InventoryService`

Consolidated service for AWS resource inventory.

<div class="api-signature">

```python
class remora_fin.services.inventory_service.InventoryService(session: AWSSession | None = None, cache: CacheService | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession \| None` | `None` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |
| `cache` | `CacheService \| None` | `None` | Serviço de cache opcional. Quando `None`, usa a configuração padrão do projeto. |

## Métodos, atributos e detalhes

::: remora_fin.services.inventory_service.InventoryService
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
