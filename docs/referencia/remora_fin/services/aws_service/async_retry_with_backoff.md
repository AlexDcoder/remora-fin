---
title: async_retry_with_backoff
---

# async_retry_with_backoff

`remora_fin.services.aws_service.async_retry_with_backoff`

Decorator: retry on throttling/transient errors with exponential backoff (async).

<div class="api-signature">

```python
def remora_fin.services.aws_service.async_retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 30.0)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `max_retries` | `int` | `3` | Valor usado por esta API no campo `max_retries`. Consulte as notas e os métodos abaixo. |
| `base_delay` | `float` | `1.0` | Valor usado por esta API no campo `base_delay`. Consulte as notas e os métodos abaixo. |
| `max_delay` | `float` | `30.0` | Valor usado por esta API no campo `max_delay`. Consulte as notas e os métodos abaixo. |

## Retorno, exceções e detalhes

::: remora_fin.services.aws_service.async_retry_with_backoff
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
