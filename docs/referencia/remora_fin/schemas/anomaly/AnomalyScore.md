---
title: AnomalyScore
---

# AnomalyScore

`remora_fin.schemas.anomaly.AnomalyScore`

AWS anomaly scores for the event.

<div class="api-signature">

```python
class remora_fin.schemas.anomaly.AnomalyScore(max_score: float, current_score: float)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `max_score` | `float` | `obrigatório` | Highest score reached during the anomaly window. |
| `current_score` | `float` | `obrigatório` | Score in the most recent observation. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.anomaly.AnomalyScore
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
