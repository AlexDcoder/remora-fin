---
title: S3Exporter
---

# S3Exporter

`remora_fin.services.report_service.S3Exporter`

Handles uploading generated reports to AWS S3.

<div class="api-signature">

```python
class remora_fin.services.report_service.S3Exporter(session: AWSSession | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `session` | `AWSSession \| None` | `None` | Sessão AWS compartilhada. Quando `None`, usa a sessão configurada como padrão. |

## Métodos, atributos e detalhes

::: remora_fin.services.report_service.S3Exporter
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
