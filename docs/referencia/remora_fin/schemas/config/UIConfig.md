---
title: UIConfig
---

# UIConfig

`remora_fin.schemas.config.UIConfig`

TUI (Text User Interface) configuration.

<div class="api-signature">

```python
class remora_fin.schemas.config.UIConfig(theme: str = 'dark', refresh_interval: int = 30, default_period_days: int = 30)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `theme` | `str` | `'dark'` | Valor usado por esta API no campo `theme`. Consulte as notas e os métodos abaixo. |
| `refresh_interval` | `int` | `30` | Valor usado por esta API no campo `refresh_interval`. Consulte as notas e os métodos abaixo. |
| `default_period_days` | `int` | `30` | Valor usado por esta API no campo `default_period_days`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.config.UIConfig
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
