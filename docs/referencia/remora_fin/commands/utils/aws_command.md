---
title: aws_command
---

# aws_command

`remora_fin.commands.utils.aws_command`

Decorator to handle AWS session initialization and validation for commands.

<div class="api-signature">

```python
def remora_fin.commands.utils.aws_command(func: Callable[..., Any])
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `func` | `Callable[..., Any]` | `obrigatório` | Valor usado por esta API no campo `func`. Consulte as notas e os métodos abaixo. |

## Retorno, exceções e detalhes

::: remora_fin.commands.utils.aws_command
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
