---
title: RemoraApp
---

# RemoraApp

`remora_fin.ui.app.RemoraApp`

Main application facade.

<div class="api-signature">

```python
class remora_fin.ui.app.RemoraApp(region: str = 'us-east-1', profile: str = 'default', default_days: int = 30, theme: str = 'dark')
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `region` | `str` | `'us-east-1'` | Região AWS usada como filtro. `None` não adiciona filtro regional. |
| `profile` | `str` | `'default'` | Nome do perfil de credenciais AWS. |
| `default_days` | `int` | `30` | Valor usado por esta API no campo `default_days`. Consulte as notas e os métodos abaixo. |
| `theme` | `str` | `'dark'` | Valor usado por esta API no campo `theme`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.ui.app.RemoraApp
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
