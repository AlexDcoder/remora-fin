"""Coverage for the inventory services exposed by the dashboard selector."""

from remora_fin.services.inventory_service import RESOURCE_REGISTRY
from remora_fin.ui.widgets.dashboard import DashboardWidget


def test_dashboard_services_have_inventory_registry_entries() -> None:
    supported = set(DashboardWidget.SUPPORTED_SERVICES) - {"All Services"}
    missing = {service for service in supported if service.lower() not in RESOURCE_REGISTRY}

    assert not missing
