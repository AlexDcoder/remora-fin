---
title: remora_fin.schemas.finops
---

# `remora_fin.schemas.finops`

Schemas for local FinOps planning, history, alerts, and allocation.

## Classes

- [`Alert`](Alert.md) — A local FinOps alert generated from evidence.
- [`AlertStatus`](AlertStatus.md) — Local alert lifecycle state.
- [`AllocationEntry`](AllocationEntry.md) — Cost assigned to a business owner or classification.
- [`Budget`](Budget.md) — A monthly local spending target.
- [`BudgetCheck`](BudgetCheck.md) — Evaluated state of a budget for a calendar month.
- [`BudgetScope`](BudgetScope.md) — Supported cost dimensions for a local budget.
- [`BudgetStatus`](BudgetStatus.md) — Budget health state.
- [`HistorySnapshot`](HistorySnapshot.md) — A local, reproducible cost snapshot.
- [`RecommendationRecord`](RecommendationRecord.md) — Persisted lifecycle metadata for a recommendation.
- [`RecommendationState`](RecommendationState.md) — Review state for a persisted recommendation.
