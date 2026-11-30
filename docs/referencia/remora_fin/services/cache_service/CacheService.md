---
title: CacheService
---

# CacheService

`remora_fin.services.cache_service.CacheService`

Handles local caching of Polars DataFrames using Parquet files.

<div class="api-signature">

```python
class remora_fin.services.cache_service.CacheService(cache_dir: Path = CACHE_DIR, enabled: bool = True, ttl_seconds: int = 3600, auto_cleanup: bool = True)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `cache_dir` | `Path` | `CACHE_DIR` | Diretório do cache. `None` usa o caminho configurado. |
| `enabled` | `bool` | `True` | Habilita ou desabilita o comportamento configurado. |
| `ttl_seconds` | `int` | `3600` | Tempo de vida do item de cache, em segundos. |
| `auto_cleanup` | `bool` | `True` | Valor usado por esta API no campo `auto_cleanup`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.services.cache_service.CacheService
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
