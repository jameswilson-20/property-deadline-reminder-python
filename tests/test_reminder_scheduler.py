from datetime import date

from reminder_scheduler import reminder_due


def test_deadline_within_three_days_gets_a_reminder():
    today = date(2026, 10, 24)

    assert reminder_due(date(2026, 10, 27), today) is True
    assert reminder_due(date(2026, 10, 28), today) is False
