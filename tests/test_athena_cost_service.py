"""Tests for safe CUR query construction through Athena."""

from datetime import date
from unittest.mock import MagicMock

import pytest

from remora_fin.services.athena_cost_service import AthenaCostService


def test_athena_query_groups_costs_by_service_and_linked_account() -> None:
    service = AthenaCostService(
        MagicMock(), database="cur_db", table="cur_table", output_location="s3://results/"
    )

    query = service.build_query(date(2026, 1, 1), date(2026, 2, 1), ["111122223333", "444455556666"])

    assert 'FROM "cur_db"."cur_table"' in query
    assert "line_item_usage_account_id IN ('111122223333', '444455556666')" in query
    assert "GROUP BY 1, 2, 3" in query


def test_athena_rejects_unsafe_identifiers_and_account_filters() -> None:
    with pytest.raises(ValueError, match="database and table"):
        AthenaCostService(MagicMock(), database="cur-db", table="costs", output_location="s3://results/")

    service = AthenaCostService(MagicMock(), database="cur", table="costs", output_location="s3://results/")
    with pytest.raises(ValueError, match="numeric account"):
        service.build_query(date(2026, 1, 1), date(2026, 2, 1), ["not-an-account"])
