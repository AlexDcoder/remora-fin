---
title: remora_fin.services.report_service
---

# `remora_fin.services.report_service`

Report Service — Export cost analysis in multiple formats.

## Classes

- [`ExcelFormatter`](ExcelFormatter.md) — Excel formatter using Polars and xlsxwriter.
- [`FastTableFormatter`](FastTableFormatter.md) — Fast exporter leveraging Polars for CSV format.
- [`JSONFormatter`](JSONFormatter.md) — Serialize typed reports without losing Decimal or date values.
- [`MarkdownFormatter`](MarkdownFormatter.md) — Markdown formatter for documentation-ready reports.
- [`PDFFormatter`](PDFFormatter.md) — PDF formatter leveraging the fpdf2 library.
- [`ReportFormatter`](ReportFormatter.md) — Abstract base class for report formatters (Strategy Interface).
- [`ReportService`](ReportService.md) — Orchestrates report generation using the Strategy pattern.
- [`S3Exporter`](S3Exporter.md) — Handles uploading generated reports to AWS S3.
