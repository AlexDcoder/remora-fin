"""Read-only AWS CUR cost queries through Athena."""

from __future__ import annotations

import asyncio
import re
import time
from collections import defaultdict
from datetime import date
from decimal import Decimal

from remora_fin.schemas.common import DateRange
from remora_fin.schemas.cost import CostBreakdown, CostEntry, CostGroup, CostSummary, CostTrend, CostTrendPoint
from remora_fin.services.aws_service import AWSSession

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class AthenaCostService:
    """Query a Cost and Usage Report (CUR) table registered in Athena.

    The default column names match the Athena CUR integration. Organizations
    using a custom view can expose those same aliases to use this service.
    """

    def __init__(
        self,
        session: AWSSession,
        *,
        database: str,
        table: str,
        output_location: str,
        workgroup: str = "primary",
    ) -> None:
        self._session = session
        self._database = self._identifier(database)
        self._table = self._identifier(table)
        self._output_location = output_location
        self._workgroup = workgroup

    @staticmethod
    def _identifier(value: str) -> str:
        if not _IDENTIFIER.fullmatch(value):
            raise ValueError("Athena database and table names may contain only letters, numbers, and underscores.")
        return value

    @staticmethod
    def _accounts_clause(accounts: list[str] | None) -> str:
        if not accounts:
            return ""
        if any(not account.isdigit() for account in accounts):
            raise ValueError("AWS account filters must contain only numeric account IDs.")
        values = ", ".join(f"'{account}'" for account in accounts)
        return f" AND line_item_usage_account_id IN ({values})"

    def build_query(self, start: date, end: date, accounts: list[str] | None = None) -> str:
        """Build the daily service/account aggregation sent to Athena."""
        return (
            "SELECT CAST(line_item_usage_start_date AS date) AS usage_date, "
            "line_item_usage_account_id AS account_id, "
            "COALESCE(product_product_name, line_item_product_code) AS service, "
            "SUM(CAST(line_item_unblended_cost AS DECIMAL(38, 10))) AS cost "
            f'FROM "{self._database}"."{self._table}" '
            f"WHERE line_item_usage_start_date >= TIMESTAMP '{start.isoformat()} 00:00:00' "
            f"AND line_item_usage_start_date < TIMESTAMP '{end.isoformat()} 00:00:00'"
            f"{self._accounts_clause(accounts)} "
            "GROUP BY 1, 2, 3 ORDER BY 1, 3, 2"
        )

    def _query(self, query: str) -> list[dict[str, str]]:
        client = self._session.athena()
        execution = client.start_query_execution(
            QueryString=query,
            QueryExecutionContext={"Database": self._database},
            ResultConfiguration={"OutputLocation": self._output_location},
            WorkGroup=self._workgroup,
        )
        query_id = execution["QueryExecutionId"]
        while True:
            state = client.get_query_execution(QueryExecutionId=query_id)["QueryExecution"]["Status"]["State"]
            if state == "SUCCEEDED":
                break
            if state in {"FAILED", "CANCELLED"}:
                raise RuntimeError(f"Athena query {state.lower()}: {query_id}")
            time.sleep(0.5)

        rows: list[dict[str, str]] = []
        token: str | None = None
        headers: list[str] | None = None
        while True:
            response = client.get_query_results(QueryExecutionId=query_id, **({"NextToken": token} if token else {}))
            for row in response["ResultSet"]["Rows"]:
                values = [item.get("VarCharValue", "") for item in row["Data"]]
                if headers is None:
                    headers = values
                elif len(values) == len(headers):
                    rows.append(dict(zip(headers, values, strict=True)))
            token = response.get("NextToken")
            if not token:
                return rows

    async def get_cost_breakdown_async(
        self, start: date, end: date, accounts: list[str] | None = None
    ) -> CostBreakdown:
        rows = await asyncio.to_thread(self._query, self.build_query(start, end, accounts))
        entries = [
            CostEntry(
                date=date.fromisoformat(row["usage_date"]),
                service=row["service"] or "Unknown",
                linked_account=row["account_id"] or "Unknown",
                unblended_cost=max(Decimal(row["cost"] or "0"), Decimal("0")),
            )
            for row in rows
        ]
        by_service: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
        by_day: dict[date, Decimal] = defaultdict(lambda: Decimal("0"))
        by_account: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
        for entry in entries:
            by_service[entry.service] += entry.unblended_cost
            by_day[entry.date] += entry.unblended_cost
            by_account[entry.account] += entry.unblended_cost
        total = sum(by_service.values(), Decimal("0"))
        groups = [
            CostGroup(key=name, cost=cost, percentage=float(cost / total * 100) if total else 0)
            for name, cost in sorted(by_service.items(), key=lambda item: item[1], reverse=True)
        ]
        daily = list(by_day.values()) or [Decimal("0")]
        summary = CostSummary(
            total_cost=total,
            daily_average=total / max((end - start).days, 1),
            max_daily_cost=max(daily),
            min_daily_cost=min(daily),
            top_service=groups[0].key if groups else "None",
            top_account=max(by_account, key=lambda account: by_account[account]) if by_account else None,
            num_services=len(by_service),
            num_accounts=len(by_account),
        )
        return CostBreakdown(
            period=DateRange(start=start, end=end), granularity="DAILY", entries=entries, groups=groups, summary=summary
        )

    async def get_daily_trend_async(self, start: date, end: date, accounts: list[str] | None = None) -> CostTrend:
        breakdown = await self.get_cost_breakdown_async(start, end, accounts)
        daily: dict[date, Decimal] = defaultdict(lambda: Decimal("0"))
        for entry in breakdown.entries:
            daily[entry.date] += entry.unblended_cost
        return CostTrend(
            period=DateRange(start=start, end=end),
            granularity="DAILY",
            metric="UnblendedCost",
            points=[CostTrendPoint(date=day, cost=cost) for day, cost in sorted(daily.items())],
        )
