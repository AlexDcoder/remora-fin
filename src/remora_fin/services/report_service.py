"""Report Service — Export cost analysis in multiple formats.

This service utilizes a Strategy pattern to support multiple export formats
including PDF, Excel, JSON, CSV, Parquet, and Markdown. It also
includes an S3 exporter for remote storage.
"""

from __future__ import annotations

import io
import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal
from typing import Any, ClassVar

import polars as pl
import xlsxwriter
from fpdf import FPDF
from fpdf.enums import XPos, YPos

from remora_fin.schemas import (
    AnomalyReport,
    CostBreakdown,
    CostGroup,
    CostTrend,
    CostTrendPoint,
    ForecastResult,
    FullReport,
    RecommendationSummary,
    ReportConfig,
    ReportMetadata,
)
from remora_fin.services.aws_service import AWSSession

logger = logging.getLogger(__name__)


class S3Exporter:
    """Handles uploading generated reports to AWS S3."""

    def __init__(self, session: AWSSession | None = None) -> None:
        self._session = session or AWSSession.get_instance()

    def upload(self, content: bytes | str, bucket: str, key: str) -> str:
        s3 = self._session.s3()
        body = content if isinstance(content, bytes) else content.encode("utf-8")
        s3.put_object(Bucket=bucket, Key=key, Body=body)
        logger.info("Report uploaded to [blue]s3://%s/%s[/]", bucket, key)
        return f"s3://{bucket}/{key}"


class ReportFormatter(ABC):
    """Abstract base class for report formatters (Strategy Interface)."""

    @abstractmethod
    def format_cost(
        self,
        data: CostBreakdown | CostTrend,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | str | FPDF: ...

    @abstractmethod
    def format_anomalies(
        self,
        data: AnomalyReport,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | str | FPDF: ...

    @abstractmethod
    def format_forecast(
        self,
        data: ForecastResult,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | str | FPDF: ...

    @abstractmethod
    def format_infrastructure(
        self,
        data: dict[str, int],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | str | FPDF: ...

    @abstractmethod
    def format_governance(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | str | FPDF: ...

    @abstractmethod
    def format_unit_economics(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | str | FPDF: ...

    @abstractmethod
    def format_pricing(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | str | FPDF: ...

    @abstractmethod
    def format_recommendations(
        self,
        data: RecommendationSummary,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | str | FPDF: ...

    @abstractmethod
    def format_full(
        self, data: FullReport, metadata: ReportMetadata | None = None, config: ReportConfig | None = None
    ) -> bytes | str: ...


class PDFFormatter(ReportFormatter):
    """PDF formatter leveraging the fpdf2 library."""

    def _create_base_pdf(self, title: str, metadata: ReportMetadata | None = None) -> FPDF:
        pdf = FPDF()
        pdf.add_page()
        self._add_header(pdf, title, metadata)
        return pdf

    def _add_header(self, pdf: FPDF, title: str, metadata: ReportMetadata | None = None) -> None:
        pdf.set_font("Helvetica", "B", 20)
        pdf.set_text_color(44, 62, 80)
        pdf.cell(0, 15, "REMORA | FinOps Report", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")

        pdf.set_draw_color(44, 62, 80)
        pdf.line(10, 25, 200, 25)
        pdf.ln(5)

        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(100, 100, 100)

        gen_time = (
            metadata.generated_at.strftime("%Y-%m-%d %H:%M:%S")
            if metadata
            else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        pdf.cell(100, 5, f"Generated: {gen_time}", new_x=XPos.RIGHT, new_y=YPos.TOP)

        if metadata:
            pdf.cell(
                0, 5, f"Account: {metadata.account_id or 'Unknown'}", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R"
            )
            pdf.cell(100, 5, f"User: {metadata.generated_by or 'Unknown'}", new_x=XPos.RIGHT, new_y=YPos.TOP)
            pdf.cell(
                0,
                5,
                f"Period: {metadata.period.start} to {metadata.period.end}",
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
                align="R",
            )
        else:
            pdf.ln(5)

        pdf.ln(10)

    def _draw_bar_chart(self, pdf: FPDF, groups: list[CostGroup], title: str) -> None:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(44, 62, 80)
        pdf.cell(0, 10, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(4)

        max_w = 140
        top_groups = sorted(groups, key=lambda x: (x.cost, x.usage_quantity), reverse=True)[:6]
        if not top_groups:
            return

        max_val = float(max((g.cost if g.cost > 0 else g.usage_quantity) for g in top_groups)) if top_groups else 1.0

        for g in top_groups:
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(0, 0, 0)
            pdf.cell(40, 6, f"{g.key[:18]}", new_x=XPos.RIGHT, new_y=YPos.TOP)

            val = float(g.cost) if g.cost > 0 else float(g.usage_quantity)
            bar_w = (val / max_val) * max_w if max_val > 0 else 0
            pdf.set_fill_color(52, 152, 219)
            pdf.rect(pdf.get_x(), pdf.get_y() + 1, bar_w, 4, "F")

            pdf.set_x(pdf.get_x() + max_w + 5)
            display_str = f"${g.cost:,.2f}" if g.cost > 0 else f"{g.usage_quantity:,.2f}"
            pdf.cell(0, 6, display_str, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(2)
        pdf.ln(8)

    def _draw_line_chart(self, pdf: FPDF, points: list[CostTrendPoint], title: str, show_labels: bool = True) -> None:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(44, 62, 80)
        pdf.cell(0, 10, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(4)

        if not points:
            return

        h = 40
        w = 170
        x_start = pdf.get_x() + 15
        y_start = pdf.get_y()

        pdf.set_draw_color(230, 230, 230)
        pdf.rect(x_start, y_start, w, h)

        max_cost = float(max(p.cost for p in points)) if points else 1.0
        min_cost = float(min(p.cost for p in points)) if points else 0.0
        cost_range = max_cost - min_cost if max_cost != min_cost else 1.0

        if show_labels:
            pdf.set_font("Helvetica", "", 7)
            pdf.set_text_color(120, 120, 120)
            pdf.text(x_start - 14, y_start + 2, f"${max_cost:,.0f}")
            pdf.text(x_start - 14, y_start + h, f"${min_cost:,.0f}")
            start_date = str(points[0].date)
            end_date = str(points[-1].date)
            pdf.text(x_start, y_start + h + 4, start_date)
            pdf.text(x_start + w - 18, y_start + h + 4, end_date)

        pdf.set_draw_color(41, 128, 185)
        pdf.set_line_width(0.5)

        step_x = w / (len(points) - 1) if len(points) > 1 else w

        prev_x, prev_y = 0.0, 0.0
        for i, p in enumerate(points):
            curr_x = x_start + (i * step_x)
            curr_y = y_start + h - ((float(p.cost) - min_cost) / cost_range * h)

            if i > 0:
                pdf.line(prev_x, prev_y, curr_x, curr_y)
            prev_x, prev_y = curr_x, curr_y

        pdf.set_y(y_start + h + 6)
        pdf.ln(4)

    def format_cost(
        self,
        data: CostBreakdown | CostTrend,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | FPDF:
        title = "Cost Analysis Report"
        is_partial = pdf is not None
        config = config or ReportConfig()

        if not pdf:
            pdf = self._create_base_pdf(title, metadata)
        else:
            pdf.add_page()
            self._add_header(pdf, title, metadata)

        if isinstance(data, CostBreakdown):
            if data.summary:
                pdf.set_fill_color(240, 240, 240)
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 12, "  Executive Summary", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
                pdf.set_font("Helvetica", "", 10)
                pdf.cell(60, 10, f"  Total Cost: ${data.summary.total_cost:,.2f}", new_x=XPos.RIGHT, new_y=YPos.TOP)
                pdf.cell(60, 10, f"  Daily Avg: ${data.summary.daily_average:,.2f}", new_x=XPos.RIGHT, new_y=YPos.TOP)
                pdf.cell(0, 10, f"  Top Service: {data.summary.top_service}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                pdf.ln(8)

            if config.include_charts:
                self._draw_bar_chart(pdf, data.groups, "Visual Breakdown (Top Services)")

            pdf.set_font("Helvetica", "B", 10)
            pdf.set_fill_color(44, 62, 80)
            pdf.set_text_color(255, 255, 255)
            pdf.cell(70, 10, " Service / Dimension", border=1, fill=True)
            pdf.cell(45, 10, " Usage (Quantity)", border=1, fill=True, align="C")
            pdf.cell(40, 10, " Cost (USD)", border=1, fill=True, align="C")
            pdf.cell(35, 10, " % of Total", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(0, 0, 0)
            for g in data.groups[:40]:
                pdf.cell(70, 8, f" {g.key[:40]}", border=1)
                pdf.cell(45, 8, f"{g.usage_quantity:,.2f}", border=1, align="R")
                pdf.cell(40, 8, f"${g.cost:,.2f}", border=1, align="R")
                pdf.cell(35, 8, f"{g.percentage:.1f}%", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")
        else:
            if config.include_charts:
                self._draw_line_chart(pdf, data.points, "Cost Progression Over Time", show_labels=config.chart_labels)

            pdf.set_font("Helvetica", "B", 10)
            pdf.set_fill_color(44, 62, 80)
            pdf.set_text_color(255, 255, 255)
            pdf.cell(50, 10, " Date", border=1, fill=True)
            pdf.cell(70, 10, " Usage Quantity", border=1, fill=True, align="C")
            pdf.cell(70, 10, " Cost (USD)", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(0, 0, 0)
            for p in data.points[-60:]:
                pdf.cell(50, 8, f" {p.date}", border=1)
                pdf.cell(70, 8, f"{p.usage:,.2f}", border=1, align="R")
                pdf.cell(70, 8, f"${p.cost:,.2f}", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")

        return pdf if is_partial else bytes(pdf.output())

    def format_anomalies(
        self,
        data: AnomalyReport,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | FPDF:
        title = "Anomaly Detection Report"
        is_partial = pdf is not None

        if not pdf:
            pdf = self._create_base_pdf(title, metadata)
        else:
            pdf.add_page()
            self._add_header(pdf, title, metadata)

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 10, f"Total Spikes Detected: {data.total_anomalies}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(8)

        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(192, 57, 43)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(50, 10, " Service", border=1, fill=True)
        pdf.cell(30, 10, " Severity", border=1, fill=True, align="C")
        pdf.cell(35, 10, " Actual Cost", border=1, fill=True, align="C")
        pdf.cell(35, 10, " Expected", border=1, fill=True, align="C")
        pdf.cell(40, 10, " Variance %", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(0, 0, 0)
        for a in data.anomalies[:40]:
            trc = (
                a.top_root_cause()
                if callable(getattr(a, "top_root_cause", None))
                else getattr(a, "top_root_cause", None)
            )
            pdf.cell(50, 8, f" {trc or 'Unknown'}", border=1)
            pdf.cell(30, 8, f" {a.severity.value.upper()}", border=1, align="C")
            pdf.cell(35, 8, f"${a.impact.total_actual_spend:,.2f} ", border=1, align="R")
            pdf.cell(35, 8, f"${a.impact.total_expected_spend:,.2f} ", border=1, align="R")
            pdf.cell(40, 8, f"{a.variance_percentage:+.1f}% ", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")

        return pdf if is_partial else bytes(pdf.output())

    def format_forecast(
        self,
        data: ForecastResult,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | FPDF:
        title = "Spend Forecast Projection"
        is_partial = pdf is not None
        config = config or ReportConfig()

        if not pdf:
            pdf = self._create_base_pdf(title, metadata)
        else:
            pdf.add_page()
            self._add_header(pdf, title, metadata)

        total_predicted_cost_attr = getattr(data, "total_predicted_cost", None)
        total_predicted = (
            total_predicted_cost_attr() if callable(total_predicted_cost_attr) else total_predicted_cost_attr
        )

        if total_predicted is not None and total_predicted > 0:
            pdf.set_fill_color(230, 240, 230)
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(
                0,
                12,
                f"  Estimated Total for Period: ${data.total_predicted_cost:,.2f}",
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
                fill=True,
            )
            pdf.ln(6)

        if config.include_charts:
            trend_points = [CostTrendPoint(date=p.date, cost=p.predicted_cost) for p in data.predictions]
            self._draw_line_chart(pdf, trend_points, "Projected Spend Progression", show_labels=config.chart_labels)

        if data.grouped_predictions:
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(44, 62, 80)
            pdf.cell(0, 10, "Projected Service Breakdown", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(4)

            pdf.set_font("Helvetica", "B", 9)
            pdf.set_fill_color(240, 240, 240)
            pdf.cell(100, 8, " Service", border=1, fill=True)
            pdf.cell(
                80, 8, " Predicted Period Spend", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C"
            )

            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(0, 0, 0)
            for svc, points in data.grouped_predictions.items():
                svc_total = sum(p.predicted_cost for p in points)
                pdf.cell(100, 7, f" {svc}", border=1)
                pdf.cell(80, 7, f"${svc_total:,.2f} ", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")
            pdf.ln(8)

        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(39, 174, 96)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(95, 10, " Date", border=1, fill=True)
        pdf.cell(95, 10, " Predicted Cost (USD)", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(0, 0, 0)
        for p in data.predictions[:60]:
            pdf.cell(95, 8, f" {p.date}", border=1)
            pdf.cell(95, 8, f"${p.predicted_cost:,.2f} ", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")

        return pdf if is_partial else bytes(pdf.output())

    def format_infrastructure(
        self,
        data: dict[str, int],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | FPDF:
        title = "Infrastructure Inventory Summary"
        is_partial = pdf is not None

        if not pdf:
            pdf = self._create_base_pdf(title, metadata)
        else:
            pdf.add_page()
            self._add_header(pdf, title, metadata)

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 10, "Resource Counts", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(4)

        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(52, 152, 219)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(100, 10, " Service", border=1, fill=True)
        pdf.cell(80, 10, " Count", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(0, 0, 0)
        for svc, count in sorted(data.items()):
            pdf.cell(100, 8, f" {svc.upper()}", border=1)
            pdf.cell(80, 8, f"{count} ", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")

        return pdf if is_partial else bytes(pdf.output())

    def format_governance(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | FPDF:
        title = "Governance & Compliance Report"
        is_partial = pdf is not None

        if not pdf:
            pdf = self._create_base_pdf(title, metadata)
        else:
            pdf.add_page()
            self._add_header(pdf, title, metadata)

        score = data.get("score", 0)
        compliant = data.get("compliant_resources", 0)
        non_compliant = data.get("non_compliant_resources", 0)
        total = data.get("total_resources", 0)

        pdf.set_fill_color(245, 245, 245)
        pdf.set_font("Helvetica", "B", 12)
        color = (39, 174, 96) if score >= 80 else (230, 126, 34) if score >= 50 else (192, 57, 43)
        pdf.set_text_color(*color)
        pdf.cell(0, 15, f"  Tag Compliance Score: {score:.1f}%", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        pdf.ln(5)

        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(60, 10, f"Compliant: {compliant}", new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.cell(60, 10, f"Non-Compliant: {non_compliant}", new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.cell(0, 10, f"Total Resources: {total}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(8)

        if data.get("details"):
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_fill_color(44, 62, 80)
            pdf.set_text_color(255, 255, 255)
            pdf.cell(140, 10, " Resource ARN", border=1, fill=True)
            pdf.cell(50, 10, " Status", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(0, 0, 0)
            for item in data["details"][:50]:
                status = "COMPLIANT" if item.get("is_compliant") else "NON-COMPLIANT"
                pdf.cell(140, 8, f" {item['arn'][-80:]}", border=1)
                pdf.cell(50, 8, f" {status}", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

        return pdf if is_partial else bytes(pdf.output())

    def format_unit_economics(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | FPDF:
        title = "Unit Economics & Efficiency"
        is_partial = pdf is not None

        if not pdf:
            pdf = self._create_base_pdf(title, metadata)
        else:
            pdf.add_page()
            self._add_header(pdf, title, metadata)

        if "ec2" in data:
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 10, "EC2 Optimization & Savings Opportunities", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(2)

            pdf.set_font("Helvetica", "B", 9)
            pdf.set_fill_color(44, 62, 80)
            pdf.set_text_color(255, 255, 255)
            pdf.cell(55, 8, " Instance Name", border=1, fill=True)
            pdf.cell(30, 8, " Type", border=1, fill=True, align="C")
            pdf.cell(25, 8, " Avg CPU", border=1, fill=True, align="C")
            pdf.cell(40, 8, " Potential Waste (7d)", border=1, fill=True, align="C")
            pdf.cell(40, 8, " Status", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(0, 0, 0)
            for inst in data["ec2"][:20]:
                status = "Underutilized" if inst.get("is_underutilized") else "Efficient"
                pdf.cell(55, 7, f" {inst['name'][:30]}", border=1)
                pdf.cell(30, 7, f"{inst['type']}", border=1, align="C")
                pdf.cell(25, 7, f"{inst['avg_cpu']:.1f}%", border=1, align="C")
                pdf.cell(40, 7, f"${inst['potential_savings_7d']:,.2f} ", border=1, align="R")
                pdf.cell(40, 7, f" {status}", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
            pdf.ln(8)

        if "s3" in data:
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 10, "S3 Storage Efficiency", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(2)

            pdf.set_font("Helvetica", "B", 9)
            pdf.set_fill_color(44, 62, 80)
            pdf.set_text_color(255, 255, 255)
            pdf.cell(140, 8, " Bucket Name", border=1, fill=True)
            pdf.cell(50, 8, " Standard Rate/GB", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(0, 0, 0)
            for b in data["s3"][:20]:
                pdf.cell(140, 7, f" {b['name']}", border=1)
                pdf.cell(
                    50, 7, f"${b['standard_rate_gb']:.4f} ", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R"
                )

        return pdf if is_partial else bytes(pdf.output())

    def format_pricing(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | FPDF:
        title = "Pricing Benchmarks Summary"
        is_partial = pdf is not None

        if not pdf:
            pdf = self._create_base_pdf(title, metadata)
        else:
            pdf.add_page()
            self._add_header(pdf, title, metadata)

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 10, "Current Unit Rates (Region Context)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(4)

        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(52, 152, 219)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(120, 10, " Service / Component", border=1, fill=True)
        pdf.cell(70, 10, " Rate (USD)", border=1, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(0, 0, 0)
        for label, rate in sorted(data.items()):
            pdf.cell(120, 8, f" {label}", border=1)
            pdf.cell(70, 8, f"${rate:.6f} ", border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")

        return pdf if is_partial else bytes(pdf.output())

    def format_recommendations(
        self,
        data: RecommendationSummary,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: FPDF | None = None,
    ) -> bytes | FPDF:
        title = "FinOps Recommendations"
        is_partial = pdf is not None
        if not pdf:
            pdf = self._create_base_pdf(title, metadata)
        else:
            pdf.add_page()
            self._add_header(pdf, title, metadata)

        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(
            0,
            9,
            f"Findings: {data.total_findings} | Estimated monthly savings: ${data.total_estimated_monthly_savings:,.2f}",
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        pdf.ln(3)
        for item in data.recommendations[:40]:
            if pdf.get_y() > 260:
                pdf.add_page()
            savings = (
                f"${item.estimated_monthly_savings:,.2f}/month"
                if item.estimated_monthly_savings is not None
                else "Savings not estimated"
            )
            pdf.set_font("Helvetica", "B", 9)
            pdf.multi_cell(
                0,
                6,
                f"[{item.severity.value.upper()}] {item.service} - {item.title} ({savings})",
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
            )
            pdf.set_font("Helvetica", "", 8)
            pdf.multi_cell(
                0,
                5,
                f"Resource: {item.resource_id}\nEvidence: {'; '.join(item.evidence)}",
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
            )
            pdf.set_font("Helvetica", "I", 8)
            pdf.multi_cell(
                0,
                5,
                f"Suggested action: {item.suggested_action}",
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
            )
            pdf.ln(2)
        return pdf if is_partial else bytes(pdf.output())

    def format_full(
        self, data: FullReport, metadata: ReportMetadata | None = None, config: ReportConfig | None = None
    ) -> bytes:
        pdf = FPDF()
        config = config or ReportConfig()
        if data.cost_breakdown:
            self.format_cost(data.cost_breakdown, metadata, config=config, pdf=pdf)
        if data.cost_trend:
            self.format_cost(data.cost_trend, metadata, config=config, pdf=pdf)
        if data.pricing_summary:
            self.format_pricing(data.pricing_summary, metadata, config=config, pdf=pdf)
        if data.unit_economics:
            self.format_unit_economics(data.unit_economics, metadata, config=config, pdf=pdf)
        if data.anomalies:
            self.format_anomalies(data.anomalies, metadata, config=config, pdf=pdf)
        if data.forecast:
            self.format_forecast(data.forecast, metadata, config=config, pdf=pdf)
        if data.infrastructure_summary:
            self.format_infrastructure(data.infrastructure_summary, metadata, config=config, pdf=pdf)
        if data.governance:
            self.format_governance(data.governance, metadata, config=config, pdf=pdf)
        if data.recommendations:
            self.format_recommendations(data.recommendations, metadata, config=config, pdf=pdf)
        return bytes(pdf.output())


class ExcelFormatter(ReportFormatter):
    """Excel formatter using Polars and xlsxwriter."""

    def _to_df(self, data: Any) -> pl.DataFrame:
        if isinstance(data, CostBreakdown):
            return pl.DataFrame(
                [{"service": g.key, "cost": float(g.cost), "percentage": g.percentage} for g in data.groups]
            )
        elif isinstance(data, CostTrend):
            return pl.DataFrame([{"date": p.date, "cost": float(p.cost)} for p in data.points])
        elif isinstance(data, AnomalyReport):
            return pl.DataFrame(
                [
                    {
                        "id": a.id,
                        "service": a.top_root_cause,
                        "severity": a.severity.value,
                        "actual": float(a.impact.total_actual_spend),
                        "expected": float(a.impact.total_expected_spend),
                        "variance": a.variance_percentage,
                    }
                    for a in data.anomalies
                ]
            )
        elif isinstance(data, ForecastResult):
            return pl.DataFrame([{"date": p.date, "predicted_cost": float(p.predicted_cost)} for p in data.predictions])
        elif isinstance(data, dict):
            if "score" in data:
                return pl.DataFrame([{"metric": k, "value": v} for k, v in data.items() if k != "details"])
            return pl.DataFrame([{"service": k, "count": v} for k, v in data.items()])
        return pl.DataFrame()

    def format_cost(
        self,
        data: CostBreakdown | CostTrend,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> bytes:
        df = self._to_df(data)
        buf = io.BytesIO()
        df.write_excel(buf)
        return buf.getvalue()

    def format_anomalies(
        self,
        data: AnomalyReport,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> bytes:
        df = self._to_df(data)
        buf = io.BytesIO()
        df.write_excel(buf)
        return buf.getvalue()

    def format_forecast(
        self,
        data: ForecastResult,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> bytes:
        df = self._to_df(data)
        buf = io.BytesIO()
        df.write_excel(buf)
        return buf.getvalue()

    def format_infrastructure(
        self,
        data: dict[str, int],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> bytes:
        df = self._to_df(data)
        buf = io.BytesIO()
        df.write_excel(buf)
        return buf.getvalue()

    def format_governance(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> bytes:
        df = self._to_df(data)
        buf = io.BytesIO()
        df.write_excel(buf)
        return buf.getvalue()

    def format_unit_economics(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> bytes:
        df = pl.DataFrame()
        if "ec2" in data:
            df = pl.DataFrame(data["ec2"])
        buf = io.BytesIO()
        df.write_excel(buf)
        return buf.getvalue()

    def format_pricing(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> bytes:
        df = pl.DataFrame([{"Component": k, "Rate": float(v)} for k, v in data.items()])
        buf = io.BytesIO()
        df.write_excel(buf)
        return buf.getvalue()

    def format_recommendations(
        self,
        data: RecommendationSummary,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> bytes:
        df = pl.DataFrame(
            [
                {
                    "id": item.id,
                    "service": item.service,
                    "resource": item.resource_id,
                    "category": item.category.value,
                    "severity": item.severity.value,
                    "confidence": item.confidence.value,
                    "finding": item.title,
                    "evidence": "; ".join(item.evidence),
                    "suggested_action": item.suggested_action,
                    "estimated_monthly_savings": (
                        float(item.estimated_monthly_savings) if item.estimated_monthly_savings is not None else None
                    ),
                }
                for item in data.recommendations
            ]
        )
        buf = io.BytesIO()
        df.write_excel(buf)
        return buf.getvalue()

    def format_full(
        self, data: FullReport, metadata: ReportMetadata | None = None, config: ReportConfig | None = None
    ) -> bytes:
        sheets = {}
        if data.cost_breakdown:
            sheets["Cost Breakdown"] = self._to_df(data.cost_breakdown)
        if data.cost_trend:
            sheets["Cost Trend"] = self._to_df(data.cost_trend)
        if data.pricing_summary:
            sheets["Pricing Benchmarks"] = pl.DataFrame(
                [{"Component": k, "Rate": float(v)} for k, v in data.pricing_summary.items()]
            )
        if data.unit_economics:
            if "ec2" in data.unit_economics:
                sheets["EC2 Efficiency"] = pl.DataFrame(data.unit_economics["ec2"])
            if "s3" in data.unit_economics:
                sheets["S3 Rates"] = pl.DataFrame(data.unit_economics["s3"])
        if data.anomalies:
            sheets["Anomalies"] = self._to_df(data.anomalies)
        if data.forecast:
            sheets["Forecast"] = self._to_df(data.forecast)
        if data.infrastructure_summary:
            sheets["Infrastructure"] = self._to_df(data.infrastructure_summary)
        if data.governance:
            sheets["Governance"] = self._to_df(data.governance)
        if data.recommendations:
            sheets["Recommendations"] = pl.DataFrame(
                [
                    {
                        "service": item.service,
                        "resource": item.resource_id,
                        "severity": item.severity.value,
                        "confidence": item.confidence.value,
                        "finding": item.title,
                        "evidence": "; ".join(item.evidence),
                        "suggested_action": item.suggested_action,
                        "estimated_monthly_savings": (
                            float(item.estimated_monthly_savings)
                            if item.estimated_monthly_savings is not None
                            else None
                        ),
                    }
                    for item in data.recommendations.recommendations
                ]
            )

        buf = io.BytesIO()
        with xlsxwriter.Workbook(buf) as workbook:
            for name, df in sheets.items():
                df.write_excel(workbook=workbook, worksheet=name)
        return buf.getvalue()


class FastTableFormatter(ReportFormatter):
    """Fast exporter leveraging Polars for CSV format."""

    def __init__(self, format: str = "csv"):
        self._format = format

    def _to_df(self, data: Any) -> pl.DataFrame:
        if isinstance(data, CostBreakdown):
            return pl.DataFrame(
                [{"service": g.key, "cost": float(g.cost), "percentage": g.percentage} for g in data.groups]
            )
        elif isinstance(data, CostTrend):
            return pl.DataFrame([{"date": p.date, "cost": float(p.cost)} for p in data.points])
        elif isinstance(data, AnomalyReport):
            return pl.DataFrame(
                [
                    {
                        "id": a.id,
                        "service": a.top_root_cause,
                        "severity": a.severity.value,
                        "actual": float(a.impact.total_actual_spend),
                        "expected": float(a.impact.total_expected_spend),
                        "variance": a.variance_percentage,
                    }
                    for a in data.anomalies
                ]
            )
        elif isinstance(data, ForecastResult):
            return pl.DataFrame([{"date": p.date, "predicted_cost": float(p.predicted_cost)} for p in data.predictions])
        elif isinstance(data, dict):
            if "score" in data:
                return pl.DataFrame([{"score": data["score"], "compliant": data["compliant_resources"]}])
            if any(isinstance(v, (int, float, Decimal)) for v in data.values()):
                return pl.DataFrame([{"component": k, "rate": float(v)} for k, v in data.items()])
            return pl.DataFrame([{"service": k, "count": v} for k, v in data.items()])
        return pl.DataFrame()

    def _serialize(self, df: pl.DataFrame) -> str:
        buf = io.BytesIO()
        df.write_csv(buf)
        return buf.getvalue().decode("utf-8")

    def format_cost(
        self,
        data: CostBreakdown | CostTrend,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        return self._serialize(self._to_df(data))

    def format_anomalies(
        self,
        data: AnomalyReport,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        return self._serialize(self._to_df(data))

    def format_forecast(
        self,
        data: ForecastResult,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        return self._serialize(self._to_df(data))

    def format_infrastructure(
        self,
        data: dict[str, int],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        return self._serialize(self._to_df(data))

    def format_governance(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        return self._serialize(self._to_df(data))

    def format_unit_economics(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        if "ec2" in data:
            return self._serialize(pl.DataFrame(data["ec2"]))
        return "Unit economics section empty"

    def format_pricing(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        return self._serialize(self._to_df(data))

    def format_recommendations(
        self,
        data: RecommendationSummary,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        rows = [
            {
                "service": item.service,
                "resource": item.resource_id,
                "severity": item.severity.value,
                "confidence": item.confidence.value,
                "finding": item.title,
                "estimated_monthly_savings": item.estimated_monthly_savings,
            }
            for item in data.recommendations
        ]
        return self._serialize(pl.DataFrame(rows)) if rows else ""

    @staticmethod
    def _full_report_rows(data: FullReport, metadata: ReportMetadata | None) -> list[dict[str, str]]:
        """Flatten a full report into one analysis-friendly CSV table."""
        rows: list[dict[str, str]] = []

        def add(section: str, metric: str, dimension: str = "", value: Any = "", details: Any = "") -> None:
            rows.append(
                {
                    "section": section,
                    "metric": metric,
                    "dimension": dimension,
                    "value": str(value),
                    "details": json.dumps(details, default=str) if isinstance(details, (dict, list)) else str(details),
                }
            )

        if metadata:
            add("metadata", "period_start", value=metadata.period.start)
            add("metadata", "period_end", value=metadata.period.end)
            add("metadata", "account_id", value=metadata.account_id or "")

        if data.cost_breakdown:
            summary = data.cost_breakdown.summary
            if summary:
                add("cost_summary", "total_cost", value=summary.total_cost)
                add("cost_summary", "daily_average", value=summary.daily_average)
                add("cost_summary", "top_service", value=summary.top_service)
            for group in data.cost_breakdown.groups:
                add(
                    "cost_by_service",
                    "cost",
                    group.key,
                    group.cost,
                    {"percentage": group.percentage, "usage_quantity": str(group.usage_quantity)},
                )

        if data.cost_trend:
            for trend_point in data.cost_trend.points:
                add("cost_trend", "cost", str(trend_point.date), trend_point.cost)

        if data.anomalies:
            for anomaly in data.anomalies.anomalies:
                top_cause = anomaly.top_root_cause()
                add(
                    "anomalies",
                    anomaly.severity.value,
                    top_cause or anomaly.id,
                    anomaly.impact.total_impact,
                    {
                        "actual_spend": str(anomaly.impact.total_actual_spend),
                        "expected_spend": str(anomaly.impact.total_expected_spend),
                        "variance_percentage": anomaly.variance_percentage,
                    },
                )

        if data.forecast:
            for forecast_point in data.forecast.predictions:
                add("forecast", "predicted_cost", str(forecast_point.date), forecast_point.predicted_cost)

        for service, count in (data.infrastructure_summary or {}).items():
            add("infrastructure", "resource_count", service, count)

        for key, value in (data.governance or {}).items():
            add("governance", key, value=value)

        for category, value in (data.unit_economics or {}).items():
            add("unit_economics", category, value=value)

        for price_item, price_value in (data.pricing_summary or {}).items():
            add("pricing", "rate", price_item, price_value)

        if data.recommendations:
            for recommendation in data.recommendations.recommendations:
                add(
                    "recommendations",
                    recommendation.severity.value,
                    recommendation.resource_id,
                    recommendation.estimated_monthly_savings or 0,
                    {
                        "service": recommendation.service,
                        "title": recommendation.title,
                        "suggested_action": recommendation.suggested_action,
                    },
                )

        return rows

    def format_full(
        self, data: FullReport, metadata: ReportMetadata | None = None, config: ReportConfig | None = None
    ) -> str:
        columns = ["section", "metric", "dimension", "value", "details"]
        return self._serialize(pl.DataFrame(self._full_report_rows(data, metadata), schema=columns))


class MarkdownFormatter(ReportFormatter):
    """Markdown formatter for documentation-ready reports."""

    def format_cost(
        self,
        data: CostBreakdown | CostTrend,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        lines = ["# Cost Report", "", f"**Period:** {data.period.start} → {data.period.end}", ""]
        if isinstance(data, CostBreakdown) and data.summary:
            lines.extend(
                [
                    "## Summary",
                    "",
                    "| Metric | Value |",
                    "|--------|-------|",
                    f"| Total Cost | ${data.summary.total_cost:,.2f} |",
                    f"| Daily Average | ${data.summary.daily_average:,.2f} |",
                    "",
                ]
            )
        if isinstance(data, CostBreakdown):
            lines.extend(["## By Service", "", "| Service | Cost | % |", "|---------|------|---|"])
            for g in data.groups[:20]:
                lines.append(f"| {g.key} | ${g.cost:,.2f} | {g.percentage:.1f}% |")
        else:
            lines.extend(["## Daily Trend", "", "| Date | Cost |", "|------|------|"])
            for p in data.points[-30:]:
                lines.append(f"| {p.date} | ${p.cost:,.2f} |")
        return "\n".join(lines)

    def format_anomalies(
        self,
        data: AnomalyReport,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        lines = ["# Anomaly Report", "", f"**Total Anomalies:** {data.total_anomalies}", ""]
        lines.extend(
            [
                "## Details",
                "",
                "| ID | Service | Severity | Actual | Expected | Variance |",
                "|----|---------|----------|--------|----------|----------|",
            ]
        )
        for a in data.anomalies[:30]:
            # top_root_cause may be a callable or a value; handle both safely
            attr = getattr(a, "top_root_cause", None)
            if callable(attr):
                try:
                    top_cause = attr()
                except Exception:
                    top_cause = ""
            elif isinstance(attr, str):
                top_cause = attr
            else:
                top_cause = ""
            lines.append(
                f"| {a.id[:18]} | {top_cause} | {a.severity.value.upper()} | "
                f"${a.impact.total_actual_spend:,.2f} | ${a.impact.total_expected_spend:,.2f} | "
                f"{a.variance_percentage:.1f}% |"
            )
        return "\n".join(lines)

    def format_forecast(
        self,
        data: ForecastResult,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        lines = [
            "# Cost Forecast",
            "",
            f"**Total Predicted:** ${data.total_predicted_cost:,.2f}",
            "",
            "| Date | Predicted Cost |",
            "|------|---------------|",
        ]
        for p in data.predictions[:30]:
            lines.append(f"| {p.date} | ${p.predicted_cost:,.2f} |")
        return "\n".join(lines)

    def format_infrastructure(
        self,
        data: dict[str, int],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        lines = ["# Infrastructure Inventory", "", "| Service | Resource Count |", "|---------|----------------|"]
        for svc, count in sorted(data.items()):
            lines.append(f"| {svc.upper()} | {count} |")
        return "\n".join(lines)

    def format_governance(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        lines = ["# Governance & Compliance", "", f"**Compliance Score:** {data.get('score', 0):.1f}%", ""]
        lines.extend(["| Metric | Value |", "|--------|-------|"])
        lines.append(f"| Compliant Resources | {data.get('compliant_resources', 0)} |")
        lines.append(f"| Non-Compliant Resources | {data.get('non_compliant_resources', 0)} |")
        return "\n".join(lines)

    def format_unit_economics(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        lines = ["# Unit Economics & Efficiency", ""]
        if "ec2" in data:
            lines.extend(
                [
                    "## EC2 Optimization",
                    "",
                    "| Instance | Type | Avg CPU | Status | Potential Savings |",
                    "|----------|------|---------|--------|-------------------|",
                ]
            )
            for inst in data["ec2"][:15]:
                status = "Underutilized" if inst["is_underutilized"] else "Efficient"
                lines.append(
                    f"| {inst['name']} | {inst['type']} | {inst['avg_cpu']:.1f}% | {status} | ${inst['potential_savings_7d']:,.2f} |"
                )
            lines.append("")
        if "s3" in data:
            lines.extend(
                ["## S3 Storage Efficiency", "", "| Bucket | Standard Rate/GB |", "|--------|------------------|"]
            )
            for b in data["s3"][:15]:
                lines.append(f"| {b['name']} | ${b['standard_rate_gb']:.4f} |")
        return "\n".join(lines)

    def format_pricing(
        self,
        data: dict[str, Any],
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        lines = [
            "# Pricing Benchmarks",
            "",
            "| Service / Component | Rate (USD) |",
            "|---------------------|------------|",
        ]
        for label, rate in sorted(data.items()):
            lines.append(f"| {label} | ${rate:.6f} |")
        return "\n".join(lines)

    def format_recommendations(
        self,
        data: RecommendationSummary,
        metadata: ReportMetadata | None = None,
        config: ReportConfig | None = None,
        pdf: Any = None,
    ) -> str:
        lines = [
            "# FinOps Recommendations",
            "",
            f"**Findings:** {data.total_findings}",
            f"**Estimated monthly savings:** ${data.total_estimated_monthly_savings:,.2f}",
            "",
            "| Service | Severity | Confidence | Resource | Finding | Est. monthly savings |",
            "|---|---|---|---|---|---:|",
        ]
        for item in data.recommendations:
            savings = (
                f"${item.estimated_monthly_savings:,.2f}"
                if item.estimated_monthly_savings is not None
                else "Not estimated"
            )
            lines.append(
                f"| {item.service} | {item.severity.value} | {item.confidence.value} | "
                f"{item.resource_id} | {item.title} | {savings} |"
            )
            lines.append(f"\n**Evidence:** {'; '.join(item.evidence)}  ")
            lines.append(f"**Suggested action:** {item.suggested_action}\n")
        return "\n".join(lines)

    def format_full(
        self, data: FullReport, metadata: ReportMetadata | None = None, config: ReportConfig | None = None
    ) -> str:
        parts = []
        if data.cost_breakdown:
            parts.append(self.format_cost(data.cost_breakdown, metadata, config=config))
        if data.cost_trend:
            parts.append(self.format_cost(data.cost_trend, metadata, config=config))
        if data.pricing_summary:
            parts.append(self.format_pricing(data.pricing_summary, metadata, config=config))
        if data.unit_economics:
            parts.append(self.format_unit_economics(data.unit_economics, metadata, config=config))
        if data.anomalies:
            parts.append(self.format_anomalies(data.anomalies, metadata, config=config))
        if data.forecast:
            parts.append(self.format_forecast(data.forecast, metadata, config=config))
        if data.infrastructure_summary:
            parts.append(self.format_infrastructure(data.infrastructure_summary, metadata, config=config))
        if data.governance:
            parts.append(self.format_governance(data.governance, metadata, config=config))
        if data.recommendations:
            parts.append(self.format_recommendations(data.recommendations, metadata, config=config))
        return "\n\n\n".join(parts)


class JSONFormatter(ReportFormatter):
    """Serialize typed reports without losing Decimal or date values."""

    @staticmethod
    def _serialize(data: Any) -> str:
        if hasattr(data, "model_dump_json"):
            return str(data.model_dump_json(indent=2))
        return json.dumps(data, indent=2, default=str)

    def format_cost(self, data: Any, metadata: Any = None, config: Any = None, pdf: Any = None) -> str:
        return self._serialize(data)

    def format_anomalies(self, data: Any, metadata: Any = None, config: Any = None, pdf: Any = None) -> str:
        return self._serialize(data)

    def format_forecast(self, data: Any, metadata: Any = None, config: Any = None, pdf: Any = None) -> str:
        return self._serialize(data)

    def format_infrastructure(self, data: Any, metadata: Any = None, config: Any = None, pdf: Any = None) -> str:
        return self._serialize(data)

    def format_governance(self, data: Any, metadata: Any = None, config: Any = None, pdf: Any = None) -> str:
        return self._serialize(data)

    def format_unit_economics(self, data: Any, metadata: Any = None, config: Any = None, pdf: Any = None) -> str:
        return self._serialize(data)

    def format_pricing(self, data: Any, metadata: Any = None, config: Any = None, pdf: Any = None) -> str:
        return self._serialize(data)

    def format_recommendations(self, data: Any, metadata: Any = None, config: Any = None, pdf: Any = None) -> str:
        return self._serialize(data)

    def format_full(self, data: Any, metadata: Any = None, config: Any = None) -> str:
        return self._serialize(data)


class ReportService:
    """Orchestrates report generation using the Strategy pattern."""

    _formatters: ClassVar[dict[str, ReportFormatter]] = {
        "pdf": PDFFormatter(),
        "excel": ExcelFormatter(),
        "csv": FastTableFormatter(format="csv"),
        "markdown": MarkdownFormatter(),
        "json": JSONFormatter(),
    }

    def generate_report(
        self,
        data: CostBreakdown | CostTrend | AnomalyReport | ForecastResult | FullReport | RecommendationSummary,
        config: ReportConfig | None = None,
        metadata: ReportMetadata | None = None,
    ) -> str | bytes:
        config = config or ReportConfig()
        formatter = self._formatters.get(config.format.value)
        if not formatter:
            raise ValueError(f"Unknown format: {config.format.value}")

        if isinstance(data, (CostBreakdown, CostTrend)):
            content = formatter.format_cost(data, metadata, config=config)
        elif isinstance(data, AnomalyReport):
            content = formatter.format_anomalies(data, metadata, config=config)
        elif isinstance(data, ForecastResult):
            content = formatter.format_forecast(data, metadata, config=config)
        elif isinstance(data, FullReport):
            content = formatter.format_full(data, metadata, config=config)
        elif isinstance(data, RecommendationSummary):
            content = formatter.format_recommendations(data, metadata, config=config)
        elif isinstance(data, dict):
            if "ec2" in data or "s3" in data:
                content = formatter.format_unit_economics(data, metadata, config=config)
            elif any(isinstance(v, (int, float, Decimal)) for v in data.values()):
                if all(isinstance(v, int) for v in data.values()):
                    content = formatter.format_infrastructure(data, metadata, config=config)
                else:
                    content = formatter.format_pricing(data, metadata, config=config)
            else:
                content = formatter.format_infrastructure(data, metadata, config=config)
        else:
            raise TypeError(f"Unsupported data type: {type(data)}")

        if config.output_path:
            config.output_path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, (bytes, bytearray)):
                config.output_path.write_bytes(content)
            elif isinstance(content, str):
                config.output_path.write_text(content, encoding="utf-8")
            else:
                logger.warning(
                    "[yellow]Report content is neither bytes nor string[/] (type: [cyan]%s[/]). Not saved.",
                    type(content),
                )

        if isinstance(content, FPDF):
            return bytes(content.output())
        if isinstance(content, bytearray):
            return bytes(content)
        return content
