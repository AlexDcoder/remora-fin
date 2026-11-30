---
title: utilization
---

# utilization

`remora_fin.commands.utilization.utilization`

Analyze and display AWS resource utilization and pricing.

<div class="api-signature">

```python
async def remora_fin.commands.utilization.utilization(args: argparse.Namespace, session: AWSSession)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `args` | `argparse.Namespace` | `obrigatório` | Valor usado por esta API no campo `args`. Consulte as notas e os métodos abaixo. |
| `session` | `AWSSession` | `obrigatório` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |

## Retorno, exceções e detalhes

::: remora_fin.commands.utilization.utilization
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
