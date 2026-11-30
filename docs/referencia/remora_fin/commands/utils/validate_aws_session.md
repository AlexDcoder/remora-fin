---
title: validate_aws_session
---

# validate_aws_session

`remora_fin.commands.utils.validate_aws_session`

Check if AWS credentials are valid and print error if not.

<div class="api-signature">

```python
def remora_fin.commands.utils.validate_aws_session(session: AWSSession)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession` | `obrigatório` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |

## Retorno, exceções e detalhes

::: remora_fin.commands.utils.validate_aws_session
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
