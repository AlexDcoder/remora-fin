---
title: BaseService
---

# BaseService

`remora_fin.services.base_service.BaseService`

Base class for services to reduce boilerplate and unify async patterns.

<div class="api-signature">

```python
class remora_fin.services.base_service.BaseService(service_name: str, session: AWSSession | None = None, cache: CacheService | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `service_name` | `str` | `obrigatório` | Valor usado por esta API no campo `service_name`. Consulte as notas e os métodos abaixo. |
| `session` | `AWSSession \| None` | `None` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |
| `cache` | `CacheService \| None` | `None` | Serviço de cache opcional. Quando `None`, usa a configuração padrão do projeto. |

## Métodos, atributos e detalhes

::: remora_fin.services.base_service.BaseService
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
