"""Property-management reminder decisions and their scheduled delivery."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from infrai_client import CronClient


@dataclass(frozen=True)
class MaintenanceRequest:
    request_id: str
    property_name: str
    due_on: date


@dataclass(frozen=True)
class TenantDocument:
    document_id: str
    tenant_name: str
    expires_on: date


@dataclass(frozen=True)
class InspectionReminder:
    inspection_id: str
    property_name: str
    inspection_on: date


def reminder_due(deadline: date, today: date, lead_days: int = 3) -> bool:
    """Return true when a deadline is inside the reminder window."""
    return today <= deadline <= today + timedelta(days=lead_days)


def schedule_reminder(task_url: str, cron_expr: str, client: CronClient | None = None) -> str:
    """Have Infrai call the reminder worker on the requested schedule."""
    return (client or CronClient()).create_cron(cron_expr=cron_expr, task=task_url)


if __name__ == "__main__":
    today = date.today()
    request = MaintenanceRequest("m-104", "Harbor View", today + timedelta(days=2))
    print({"request_id": request.request_id, "reminder_due": reminder_due(request.due_on, today)})
