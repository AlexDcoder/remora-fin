---
title: RecommendationRecord
---

# RecommendationRecord

`remora_fin.schemas.finops.RecommendationRecord`

Persisted lifecycle metadata for a recommendation.

<div class="api-signature">

```python
class remora_fin.schemas.finops.RecommendationRecord(recommendation_id: str, state: RecommendationState = RecommendationState.NEW, owner: str | None = None, note: str | None = None, first_seen: datetime, last_seen: datetime)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `recommendation_id` | `str` | `obrigatório` | Valor usado por esta API no campo `recommendation_id`. Consulte as notas e os métodos abaixo. |
| `state` | `RecommendationState` | `RecommendationState.NEW` | Valor usado por esta API no campo `state`. Consulte as notas e os métodos abaixo. |
| `owner` | `str \| None` | `None` | Valor usado por esta API no campo `owner`. Consulte as notas e os métodos abaixo. |
| `note` | `str \| None` | `None` | Valor usado por esta API no campo `note`. Consulte as notas e os métodos abaixo. |
| `first_seen` | `datetime` | `obrigatório` | Valor usado por esta API no campo `first_seen`. Consulte as notas e os métodos abaixo. |
| `last_seen` | `datetime` | `obrigatório` | Valor usado por esta API no campo `last_seen`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.finops.RecommendationRecord
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
