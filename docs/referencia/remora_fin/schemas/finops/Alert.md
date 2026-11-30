---
title: Alert
---

# Alert

`remora_fin.schemas.finops.Alert`

A local FinOps alert generated from evidence.

<div class="api-signature">

```python
class remora_fin.schemas.finops.Alert(id: str, kind: str, severity: str, title: str, detail: str, created_at: datetime, status: AlertStatus = AlertStatus.ACTIVE, fingerprint: str)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `id` | `str` | `obrigatório` | Valor usado por esta API no campo `id`. Consulte as notas e os métodos abaixo. |
| `kind` | `str` | `obrigatório` | Valor usado por esta API no campo `kind`. Consulte as notas e os métodos abaixo. |
| `severity` | `str` | `obrigatório` | Valor usado por esta API no campo `severity`. Consulte as notas e os métodos abaixo. |
| `title` | `str` | `obrigatório` | Valor usado por esta API no campo `title`. Consulte as notas e os métodos abaixo. |
| `detail` | `str` | `obrigatório` | Valor usado por esta API no campo `detail`. Consulte as notas e os métodos abaixo. |
| `created_at` | `datetime` | `obrigatório` | Valor usado por esta API no campo `created_at`. Consulte as notas e os métodos abaixo. |
| `status` | `AlertStatus` | `AlertStatus.ACTIVE` | Valor usado por esta API no campo `status`. Consulte as notas e os métodos abaixo. |
| `fingerprint` | `str` | `obrigatório` | Valor usado por esta API no campo `fingerprint`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.finops.Alert
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
