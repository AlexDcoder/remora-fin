---
title: remora_fin.schemas.anomaly
---

# `remora_fin.schemas.anomaly`

Anomaly schemas — mapping to AWS Cost Explorer anomaly detection API.

## Classes

- [`Anomaly`](Anomaly.md) — Normalized Cost Explorer anomaly with evidence and classification.
- [`AnomalyFeedback`](AnomalyFeedback.md) — Feedback values accepted by AWS Cost Anomaly Detection.
- [`AnomalyImpact`](AnomalyImpact.md) — Observed and expected financial values for an anomaly.
- [`AnomalyReport`](AnomalyReport.md) — Aggregated anomaly result for one analysis window.
- [`AnomalyRootCause`](AnomalyRootCause.md) — One AWS dimension contributing to an anomaly.
- [`AnomalyScore`](AnomalyScore.md) — AWS anomaly scores for the event.
- [`AnomalySeverity`](AnomalySeverity.md) — Operational severity derived from an anomaly's impact percentage.
- [`AnomalyType`](AnomalyType.md) — Classification describing the observed cost behavior.
