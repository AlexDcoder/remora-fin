---
title: CacheConfig
---

# CacheConfig

`remora_fin.schemas.config.CacheConfig`

Local cache configuration for AWS API responses.

<div class="api-signature">

```python
class remora_fin.schemas.config.CacheConfig(enabled: bool = True, ttl_seconds: int = 3600, directory: Path = Path.home() / '.remora' / 'cache')
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `enabled` | `bool` | `True` | Habilita ou desabilita o comportamento configurado. |
| `ttl_seconds` | `int` | `3600` | Tempo de vida do item de cache, em segundos. |
| `directory` | `Path` | `Path.home() / '.remora' / 'cache'` | Valor usado por esta API no campo `directory`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.config.CacheConfig
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
