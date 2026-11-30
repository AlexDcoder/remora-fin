---
title: PricingDetail
---

# PricingDetail

`remora_fin.schemas.pricing.PricingDetail`

Detailed pricing information for a specific product.

<div class="api-signature">

```python
class remora_fin.schemas.pricing.PricingDetail(sku: str, attributes: ProductAttributes, prices: list[AWSPrice])
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `sku` | `str` | `obrigatório` | Valor usado por esta API no campo `sku`. Consulte as notas e os métodos abaixo. |
| `attributes` | `ProductAttributes` | `obrigatório` | Valor usado por esta API no campo `attributes`. Consulte as notas e os métodos abaixo. |
| `prices` | `list[AWSPrice]` | `obrigatório` | Valor usado por esta API no campo `prices`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.pricing.PricingDetail
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
