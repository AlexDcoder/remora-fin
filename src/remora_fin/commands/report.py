"""Report command — Generate cost reports in multiple formats."""

from __future__ import annotations

import argparse
import logging
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import rich_argparse
from rich.console import Console
from rich.panel import Panel

from remora_fin.commands.utils import aws_command, get_common_parser, parse_dates
from remora_fin.presentation import COMMAND, MUTED, SUCCESS, TEXT, animated_status
from remora_fin.schemas import (
    CostBreakdown,
    CostTrend,
    DateRange,
    FullReport,
    ReportConfig,
    ReportFilters,
    ReportFormat,
    ReportMetadata,
)
from remora_fin.services import (
    AthenaCostService,
    AWSSession,
    CostService,
    DashboardService,
    ForecastService,
    PricingService,
    RecommendationService,
    ReportService,
    UnitEconomicsService,
)

logger = logging.getLogger(__name__)
console = Console()
DEFAULT_REPORTS_DIR = "reports"


def resolve_output_path(
    output: str | None,
    *,
    filename: str,
    default_directory: Path | None = None,
) -> Path:
    """Resolve a report destination, accepting either a file or a directory.

    ``--output .`` deliberately keeps the report in the current working
    directory. Existing directories and paths ending in a separator use the
    generated report filename; any other value remains an exact file path.
    """

    if output is None:
        return (default_directory or Path.cwd() / DEFAULT_REPORTS_DIR) / filename

    destination = Path(output).expanduser()
    if destination.is_dir() or output.endswith(("/", "\\")):
        return destination / filename
    return destination


@aws_command
async def report(args: argparse.Namespace, session: AWSSession) -> None:
    """Generate a cost report."""
    start, end = parse_dates(args)

    cost_service = CostService(session)
    report_service = ReportService()
    athena_cost_service = None
    if args.source == "athena":
        if not (args.athena_database and args.athena_table and args.athena_output_location):
            raise ValueError(
                "Athena source requires --athena-database, --athena-table, and --athena-output-location."
            )
        athena_cost_service = AthenaCostService(
            session,
            database=args.athena_database,
            table=args.athena_table,
            output_location=args.athena_output_location,
            workgroup=args.athena_workgroup,
        )
        if args.type == "full":
            raise ValueError("Use --type breakdown or --type trend with --source athena.")

    # Build filters
    filters = ReportFilters(
        services=args.service if args.service else None,
    )

    # Fetch data
    metric = args.metric
    fmt = ReportFormat(args.format)
    service_filters = [s.lower() for s in args.service] if args.service else []

    # Mapping common aliases to AWS display names for better filtering
    service_aliases = {
        "s3": "simple storage service",
        "ec2": "elastic compute cloud",
        "rds": "relational database service",
        "lambda": "lambda",
        "dynamodb": "dynamodb",
        "cloudfront": "cloudfront",
        "redshift": "redshift",
        "elasticache": "elasticache",
        "sagemaker": "sagemaker",
        "api-gateway": "api gateway",
        "efs": "elastic file system",
        "elb": "elastic load balancing",
        "route53": "route 53",
        "step-functions": "step functions",
    }

    def _matches_service(aws_service_name: str) -> bool:
        if not service_filters:
            return True
        aws_name_lower = aws_service_name.lower()
        for s in service_filters:
            # Check direct match
            if s in aws_name_lower:
                return True
            # Check alias match
            alias = service_aliases.get(s)
            if alias and alias in aws_name_lower:
                return True
        return False

    data: CostBreakdown | CostTrend | FullReport

    with animated_status(f"Fetching {metric} data...", console) as status:
        logger.info("Period: [%s]%s[/] to [%s]%s[/]", SUCCESS, start, SUCCESS, end)

        if args.type == "full":
            dashboard_service = DashboardService(session)
            forecast_service = ForecastService(session)

            # Fetch summary (or dedicated service summary)
            summary_data = await dashboard_service.get_summary_parallel(days=args.days)

            # Fetch detailed breakdown
            breakdown = await cost_service.get_cost_by_service_async(start, end, metric=metric)
            if service_filters:
                # Filter breakdown entries and groups for the specific services
                filtered_entries = [e for e in breakdown.entries if _matches_service(e.service)]
                filtered_groups = [g for g in breakdown.groups if _matches_service(g.key)]

                new_summary = None
                if breakdown.summary:
                    # Recalculate summary for the specific services
                    svc_cost = sum((g.cost for g in filtered_groups), Decimal("0"))
                    new_summary = breakdown.summary.model_copy(update={"total_cost": svc_cost})

                breakdown = breakdown.model_copy(
                    update={"entries": filtered_entries, "groups": filtered_groups, "summary": new_summary}
                )

            # Fetch forecast
            try:
                forecast = await forecast_service.get_aws_native_forecast_async(
                    start=date.today(), end=date.today() + timedelta(days=args.days)
                )
            except Exception:
                forecast = None

            # Filter anomalies for the specific services
            anomalies = summary_data.get("anomalies")
            if service_filters and anomalies:
                filtered_anomalies = [
                    a for a in anomalies.anomalies if a.top_root_cause and _matches_service(a.top_root_cause)
                ]
                anomalies = anomalies.model_copy(
                    update={"anomalies": filtered_anomalies, "total_anomalies": len(filtered_anomalies)}
                )

            # Map infrastructure counts safely
            infra_data = summary_data.get("infrastructure", {})
            infra_counts = infra_data.get("counts") if isinstance(infra_data, dict) else {}

            if service_filters:
                # Keep only the requested services in the summary
                counts_items = infra_counts.items() if isinstance(infra_counts, dict) else {}
                infra_counts = {
                    k: v for k, v in counts_items if any(s in k.lower() for s in service_filters) or _matches_service(k)
                }

            # Fetch unit economics (EC2 efficiency, S3 rates)
            unit_economics = {}
            pricing_summary = {}
            recommendations = None
            try:
                ue_service = UnitEconomicsService(session)
                pricing_service = PricingService(session)
                ec2_eff = await ue_service.get_ec2_efficiency(days=args.days)
                s3_eff = await ue_service.get_s3_efficiency()
                unit_economics = {"ec2": ec2_eff, "s3": s3_eff}
                pricing_summary = pricing_service.get_region_pricing_summary(session.region)
            except Exception as e:
                logger.debug("Failed to fetch unit economics/pricing: %s", e)

            try:
                recommendations = await RecommendationService(session).get_recommendations(
                    days=args.days, services=service_filters or None
                )
            except Exception as e:
                logger.debug("Failed to fetch recommendations: %s", e)

            data = FullReport(
                cost_breakdown=breakdown,
                cost_trend=summary_data.get("cost_trend"),
                anomalies=anomalies,
                forecast=forecast,
                infrastructure_summary=infra_counts,
                governance=summary_data.get("governance"),
                unit_economics=unit_economics,
                pricing_summary=pricing_summary,
                recommendations=recommendations,
            )
        elif args.type == "trend":
            data = (
                await athena_cost_service.get_daily_trend_async(start, end, args.account)
                if athena_cost_service
                else await cost_service.get_daily_trend_async(start, end, metric=metric)
            )
        elif args.type == "account":
            data = await cost_service.get_cost_by_account_async(start, end, metric=metric)
        else:  # breakdown/service
            data = (
                await athena_cost_service.get_cost_breakdown_async(start, end, args.account)
                if athena_cost_service
                else await cost_service.get_cost_by_service_async(start, end, metric=metric)
            )
            if service_filters:
                filtered_entries = [e for e in data.entries if _matches_service(e.service)]
                filtered_groups = [g for g in data.groups if _matches_service(g.key)]
                data = data.model_copy(update={"entries": filtered_entries, "groups": filtered_groups})

        status.update(f"[bold {MUTED}]Generating report...[/]")

        # Prepare metadata
        identity = session.get_caller_identity()
        metadata = ReportMetadata(
            period=DateRange(start=start, end=end),
            generated_by=identity.get("arn"),
            account_id=identity.get("account"),
            filters_applied=filters,
        )

        # Output path
        output_ext = "xlsx" if fmt == ReportFormat.EXCEL else fmt.value
        svc_tag = f"_{'_'.join([s.lower() for s in args.service])}" if args.service else ""
        filename = f"remora_report_{args.type}{svc_tag}_{metadata.account_id or 'unknown'}_{session.region}.{output_ext}"
        output_path = resolve_output_path(args.output, filename=filename)

        config = ReportConfig(
            format=fmt,
            output_path=output_path,
            include_charts=args.include_charts,
            chart_labels=args.chart_labels,
        )

        # Generate
        report_service.generate_report(data, config, metadata)

    success_panel = Panel(
        f"[bold {SUCCESS}]Success![/]\n\n"
        f"Report Type: [{COMMAND}]{args.type.upper()}[/]\n"
        f"Format:      [{MUTED}]{fmt.value.upper()}[/]\n"
        f"Location:    [{TEXT}]{output_path.absolute()}[/]",
        title=f"[bold {COMMAND}]REMORA-FIN | Report Engine[/]",
        border_style=COMMAND,
    )
    console.print(success_panel)


def add_report_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    """Add report subparser."""
    parser = subparsers.add_parser(
        "report",
        help="Generate FinOps reports (PDF, Excel, JSON, etc.)",
        description=(
            "[bold #4b86b4]Generate comprehensive AWS cost and governance reports.[/]\n\n"
            "Includes Cost Breakdown, Daily Trends, Anomaly Detection, Forecasts, "
            "Infrastructure Inventory, and Tag Compliance (Governance)."
        ),
        formatter_class=rich_argparse.RichHelpFormatter,
        parents=[get_common_parser()],
    )
    parser.add_argument(
        "--type",
        "-t",
        choices=["breakdown", "trend", "account", "full"],
        default="full",
        help="Report depth level (default: full)",
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=["pdf", "excel", "csv", "markdown", "json"],
        default="pdf",
        help="Output file format (default: pdf).",
    )
    parser.add_argument(
        "--days",
        "-d",
        type=int,
        default=30,
        help="Number of days to look back (default: 30)",
    )
    parser.add_argument(
        "--start",
        type=str,
        default=None,
        help="Start date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--end",
        type=str,
        default=None,
        help="End date (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--metric",
        choices=[
            "UnblendedCost",
            "BlendedCost",
            "NetUnblendedCost",
            "AmortizedCost",
            "UsageQuantity",
        ],
        default="UnblendedCost",
        help="Cost metric (default: UnblendedCost)",
    )
    parser.add_argument(
        "--group-by",
        choices=["SERVICE", "LINKED_ACCOUNT", "REGION", "USAGE_TYPE"],
        default=None,
        help="Group results by dimension",
    )
    parser.add_argument(
        "--service",
        "-s",
        nargs="+",
        default=None,
        help="Filter by one or more AWS services (e.g., --service ec2 s3)",
    )
    parser.add_argument(
        "--source",
        choices=["cost-explorer", "athena"],
        default="cost-explorer",
        help="Cost source; Athena queries a CUR table and supports linked-account filters",
    )
    parser.add_argument(
        "--account",
        nargs="+",
        default=None,
        help="One or more linked AWS account IDs (supported with --source athena)",
    )
    parser.add_argument("--athena-database", help="Athena database containing the CUR table")
    parser.add_argument("--athena-table", help="Athena CUR table or compatible view")
    parser.add_argument("--athena-workgroup", default="primary", help="Athena workgroup (default: primary)")
    parser.add_argument(
        "--athena-output-location",
        help="S3 URI where Athena stores query results, e.g. s3://my-bucket/athena-results/",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output file or directory; use '.' for the current directory (default: reports/)",
    )
    parser.add_argument(
        "--include-charts",
        action="store_true",
        default=True,
        help="Include visual charts in the report (default: True)",
    )
    parser.add_argument(
        "--chart-labels",
        action="store_true",
        default=True,
        help="Show X and Y axis values on charts (default: True)",
    )
    parser.set_defaults(func=report)
