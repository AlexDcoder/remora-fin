---
title: AppSettings
---

# AppSettings

`remora_fin.schemas.config.AppSettings`

Top-level application settings.

<div class="api-signature">

```python
class remora_fin.schemas.config.AppSettings(aws: AWSConfig = factory: AWSConfig, cache: CacheConfig = factory: CacheConfig, ui: UIConfig = factory: UIConfig)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `aws` | `AWSConfig` | `factory: AWSConfig` | Valor usado por esta API no campo `aws`. Consulte as notas e os métodos abaixo. |
| `cache` | `CacheConfig` | `factory: CacheConfig` | Serviço de cache opcional. Quando `None`, usa a configuração padrão do projeto. |
| `ui` | `UIConfig` | `factory: UIConfig` | Valor usado por esta API no campo `ui`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.config.AppSettings
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
