---
title: AWSSession
---

# AWSSession

`remora_fin.services.aws_service.AWSSession`

Thread-safe multiton for AWS sessions (sync + async).

<div class="api-signature">

```python
class remora_fin.services.aws_service.AWSSession(region: str = 'us-east-1', profile: str = 'default')
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `region` | `str` | `'us-east-1'` | Região AWS usada como filtro. `None` não adiciona filtro regional. |
| `profile` | `str` | `'default'` | Nome do perfil de credenciais AWS. |

## Métodos, atributos e detalhes

::: remora_fin.services.aws_service.AWSSession
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
