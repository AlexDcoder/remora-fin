---
title: ProductAttributes
---

# ProductAttributes

`remora_fin.schemas.pricing.ProductAttributes`

Generic attributes for an AWS product (service-specific).

<div class="api-signature">

```python
class remora_fin.schemas.pricing.ProductAttributes(service_code: str, region: str | None = None, location: str | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `service_code` | `str` | `obrigatório` | Valor usado por esta API no campo `service_code`. Consulte as notas e os métodos abaixo. |
| `region` | `str \| None` | `None` | Região AWS usada como filtro. `None` não adiciona filtro regional. |
| `location` | `str \| None` | `None` | Valor usado por esta API no campo `location`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.pricing.ProductAttributes
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
