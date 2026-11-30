---
title: HistorySnapshot
---

# HistorySnapshot

`remora_fin.schemas.finops.HistorySnapshot`

A local, reproducible cost snapshot.

<div class="api-signature">

```python
class remora_fin.schemas.finops.HistorySnapshot(captured_at: datetime, period_start: date, period_end: date, profile: str, account_id: str, region: str, total_cost: Decimal, by_service: dict[str, Decimal] = factory: dict, forecast: Decimal | None = None, anomaly_count: int = 0)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `captured_at` | `datetime` | `obrigatório` | Valor usado por esta API no campo `captured_at`. Consulte as notas e os métodos abaixo. |
| `period_start` | `date` | `obrigatório` | Valor usado por esta API no campo `period_start`. Consulte as notas e os métodos abaixo. |
| `period_end` | `date` | `obrigatório` | Valor usado por esta API no campo `period_end`. Consulte as notas e os métodos abaixo. |
| `profile` | `str` | `obrigatório` | Nome do perfil de credenciais AWS. |
| `account_id` | `str` | `obrigatório` | Valor usado por esta API no campo `account_id`. Consulte as notas e os métodos abaixo. |
| `region` | `str` | `obrigatório` | Região AWS usada como filtro. `None` não adiciona filtro regional. |
| `total_cost` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `total_cost`. Consulte as notas e os métodos abaixo. |
| `by_service` | `dict[str, Decimal]` | `factory: dict` | Valor usado por esta API no campo `by_service`. Consulte as notas e os métodos abaixo. |
| `forecast` | `Decimal \| None` | `None` | Valor usado por esta API no campo `forecast`. Consulte as notas e os métodos abaixo. |
| `anomaly_count` | `int` | `0` | Valor usado por esta API no campo `anomaly_count`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.finops.HistorySnapshot
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
