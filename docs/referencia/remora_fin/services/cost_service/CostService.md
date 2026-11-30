---
title: CostService
---

# CostService

`remora_fin.services.cost_service.CostService`

Service layer for AWS Cost and Usage data management.

<div class="api-signature">

```python
class remora_fin.services.cost_service.CostService(session: AWSSession | None = None, cache: CacheService | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession \| None` | `None` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |
| `cache` | `CacheService \| None` | `None` | Serviço de cache opcional. Quando `None`, usa a configuração padrão do projeto. |

## Métodos, atributos e detalhes

::: remora_fin.services.cost_service.CostService
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
