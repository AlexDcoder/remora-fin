---
title: ResourceConfig
---

# ResourceConfig

`remora_fin.services.inventory_service.ResourceConfig`

Declarative recipe for listing and normalizing one AWS resource type.

<div class="api-signature">

```python
class remora_fin.services.inventory_service.ResourceConfig(client_name: str, paginator_name: str | None, list_method: str | None = None, result_path: list[str] | None = None, mapper: Callable[[Any], dict[str, Any]] | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `client_name` | `str` | `obrigatório` | boto3/aioboto3 service client name. |
| `paginator_name` | `str \| None` | `obrigatório` | Paginator operation, or ``None`` for a direct call. |
| `list_method` | `str \| None` | `None` | Direct async client method used without a paginator. |
| `result_path` | `list[str] \| None` | `None` | Nested response keys leading to the resource list. |
| `mapper` | `Callable[[Any], dict[str, Any]] \| None` | `None` | Optional function that converts each AWS item to a stable dict. |

## Métodos, atributos e detalhes

::: remora_fin.services.inventory_service.ResourceConfig
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
