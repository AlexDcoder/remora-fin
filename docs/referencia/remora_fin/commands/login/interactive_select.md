---
title: interactive_select
---

# interactive_select

`remora_fin.commands.login.interactive_select`

Select an option with arrows, Enter, and optional text filtering.

<div class="api-signature">

```python
def remora_fin.commands.login.interactive_select(label: str, choices: list[str], default: str | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `label` | `str` | `obrigatório` | Valor usado por esta API no campo `label`. Consulte as notas e os métodos abaixo. |
| `choices` | `list[str]` | `obrigatório` | Valor usado por esta API no campo `choices`. Consulte as notas e os métodos abaixo. |
| `default` | `str \| None` | `None` | Valor usado por esta API no campo `default`. Consulte as notas e os métodos abaixo. |

## Retorno, exceções e detalhes

::: remora_fin.commands.login.interactive_select
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
