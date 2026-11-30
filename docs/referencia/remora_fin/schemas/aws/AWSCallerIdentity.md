---
title: AWSCallerIdentity
---

# AWSCallerIdentity

`remora_fin.schemas.aws.AWSCallerIdentity`

Result of sts.get_caller_identity().

<div class="api-signature">

```python
class remora_fin.schemas.aws.AWSCallerIdentity(user_id: str, account: str, arn: str)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `user_id` | `str` | `obrigatório` | Valor usado por esta API no campo `user_id`. Consulte as notas e os métodos abaixo. |
| `account` | `str` | `obrigatório` | Valor usado por esta API no campo `account`. Consulte as notas e os métodos abaixo. |
| `arn` | `str` | `obrigatório` | Valor usado por esta API no campo `arn`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.aws.AWSCallerIdentity
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
