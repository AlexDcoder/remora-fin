---
title: UIFacade
---

# UIFacade

`remora_fin.ui.facade.UIFacade`

Facade for Textual UI to interact with services.

<div class="api-signature">

```python
class remora_fin.ui.facade.UIFacade(session: AWSSession | None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession \| None` | `obrigatório` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |

## Métodos, atributos e detalhes

::: remora_fin.ui.facade.UIFacade
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
