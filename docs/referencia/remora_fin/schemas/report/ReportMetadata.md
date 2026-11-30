---
title: ReportMetadata
---

# ReportMetadata

`remora_fin.schemas.report.ReportMetadata`

Metadata attached to generated reports.

<div class="api-signature">

```python
class remora_fin.schemas.report.ReportMetadata(generated_at: datetime = factory: datetime.now, generated_by: str | None = None, account_id: str | None = None, period: DateRange, filters_applied: ReportFilters = factory: ReportFilters, version: str = '0.1.0', data_source: str = 'AWS Cost Explorer API')
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `generated_at` | `datetime` | `factory: datetime.now` | Valor usado por esta API no campo `generated_at`. Consulte as notas e os métodos abaixo. |
| `generated_by` | `str \| None` | `None` | Valor usado por esta API no campo `generated_by`. Consulte as notas e os métodos abaixo. |
| `account_id` | `str \| None` | `None` | Valor usado por esta API no campo `account_id`. Consulte as notas e os métodos abaixo. |
| `period` | `DateRange` | `obrigatório` | Valor usado por esta API no campo `period`. Consulte as notas e os métodos abaixo. |
| `filters_applied` | `ReportFilters` | `factory: ReportFilters` | Valor usado por esta API no campo `filters_applied`. Consulte as notas e os métodos abaixo. |
| `version` | `str` | `'0.1.0'` | Valor usado por esta API no campo `version`. Consulte as notas e os métodos abaixo. |
| `data_source` | `str` | `'AWS Cost Explorer API'` | Valor usado por esta API no campo `data_source`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.report.ReportMetadata
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
