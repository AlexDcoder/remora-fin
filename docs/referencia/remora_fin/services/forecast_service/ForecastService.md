---
title: ForecastService
---

# ForecastService

`remora_fin.services.forecast_service.ForecastService`

Cost forecasting using AWS native API + local fallbacks.

<div class="api-signature">

```python
class remora_fin.services.forecast_service.ForecastService(session: AWSSession | None = None, cost_service: CostService | None = None, cache: CacheService | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession \| None` | `None` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |
| `cost_service` | `CostService \| None` | `None` | Valor usado por esta API no campo `cost_service`. Consulte as notas e os métodos abaixo. |
| `cache` | `CacheService \| None` | `None` | Serviço de cache opcional. Quando `None`, usa a configuração padrão do projeto. |

## Métodos, atributos e detalhes

::: remora_fin.services.forecast_service.ForecastService
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
