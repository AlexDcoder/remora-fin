---
title: AnomalyRootCause
---

# AnomalyRootCause

`remora_fin.schemas.anomaly.AnomalyRootCause`

One AWS dimension contributing to an anomaly.

<div class="api-signature">

```python
class remora_fin.schemas.anomaly.AnomalyRootCause(service: str, region: str | None = None, linked_account: str | None = None, linked_account_name: str | None = None, usage_type: str | None = None, contribution: Decimal = Decimal('0'))
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `service` | `str` | `obrigatório` | AWS display name of the contributing service. |
| `region` | `str \| None` | `None` | AWS region when returned by Cost Explorer; otherwise ``None``. |
| `linked_account` | `str \| None` | `None` | Payer-linked account identifier, if available. |
| `linked_account_name` | `str \| None` | `None` | Friendly linked-account name, if available. |
| `usage_type` | `str \| None` | `None` | AWS usage type associated with the contribution. |
| `contribution` | `Decimal` | `Decimal('0')` | Monetary contribution attributed to this cause. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.anomaly.AnomalyRootCause
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
