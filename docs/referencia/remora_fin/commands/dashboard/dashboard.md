---
title: dashboard
---

# dashboard

`remora_fin.commands.dashboard.dashboard`

Launch the interactive FinOps dashboard (TUI).

<div class="api-signature">

```python
async def remora_fin.commands.dashboard.dashboard(args: argparse.Namespace, session: AWSSession)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `args` | `argparse.Namespace` | `obrigatório` | Valor usado por esta API no campo `args`. Consulte as notas e os métodos abaixo. |
| `session` | `AWSSession` | `obrigatório` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |

## Retorno, exceções e detalhes

::: remora_fin.commands.dashboard.dashboard
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
