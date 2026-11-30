---
title: AWSConfig
---

# AWSConfig

`remora_fin.schemas.config.AWSConfig`

AWS connection configuration.

<div class="api-signature">

```python
class remora_fin.schemas.config.AWSConfig(profile: str = 'default', region: str = 'us-east-1', role_arn: str | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `profile` | `str` | `'default'` | Nome do perfil de credenciais AWS. |
| `region` | `str` | `'us-east-1'` | Região AWS usada como filtro. `None` não adiciona filtro regional. |
| `role_arn` | `str \| None` | `None` | Valor usado por esta API no campo `role_arn`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.config.AWSConfig
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
