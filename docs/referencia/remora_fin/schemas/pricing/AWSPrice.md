---
title: AWSPrice
---

# AWSPrice

`remora_fin.schemas.pricing.AWSPrice`

A single price point for an AWS product.

<div class="api-signature">

```python
class remora_fin.schemas.pricing.AWSPrice(rate_code: str, description: str, unit: str, price_per_unit: Decimal, currency: str = 'USD', effective_date: str | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `rate_code` | `str` | `obrigatório` | Valor usado por esta API no campo `rate_code`. Consulte as notas e os métodos abaixo. |
| `description` | `str` | `obrigatório` | Valor usado por esta API no campo `description`. Consulte as notas e os métodos abaixo. |
| `unit` | `str` | `obrigatório` | Valor usado por esta API no campo `unit`. Consulte as notas e os métodos abaixo. |
| `price_per_unit` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `price_per_unit`. Consulte as notas e os métodos abaixo. |
| `currency` | `str` | `'USD'` | Valor usado por esta API no campo `currency`. Consulte as notas e os métodos abaixo. |
| `effective_date` | `str \| None` | `None` | Valor usado por esta API no campo `effective_date`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.pricing.AWSPrice
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
