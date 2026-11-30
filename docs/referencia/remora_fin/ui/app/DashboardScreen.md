---
title: DashboardScreen
---

# DashboardScreen

`remora_fin.ui.app.DashboardScreen`

Dashboard screen with KPI overview.

<div class="api-signature">

```python
class remora_fin.ui.app.DashboardScreen(facade: UIFacade, days: int = 30)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `facade` | `UIFacade` | `obrigatório` | Valor usado por esta API no campo `facade`. Consulte as notas e os métodos abaixo. |
| `days` | `int` | `30` | Quantidade de dias da janela retrospectiva. |

## Métodos, atributos e detalhes

::: remora_fin.ui.app.DashboardScreen
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
