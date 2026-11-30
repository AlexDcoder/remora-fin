---
title: AWSCostExplorerNativeForecast
---

# AWSCostExplorerNativeForecast

`remora_fin.services.forecast_service.AWSCostExplorerNativeForecast`

DEFAULT strategy: uses AWS native get_cost_forecast() API.

<div class="api-signature">

```python
class remora_fin.services.forecast_service.AWSCostExplorerNativeForecast(session: AWSSession | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession \| None` | `None` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |

## Métodos, atributos e detalhes

::: remora_fin.services.forecast_service.AWSCostExplorerNativeForecast
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
