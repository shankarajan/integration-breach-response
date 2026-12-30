"""Work out first reporting deadlines. A planning aid, not legal advice."""

from datetime import date, datetime, timedelta


def business_days(start, count, holidays):
    """Count from the day after start. The deadline is the end of the last day."""
    day = start
    while count:
        day += timedelta(days=1)
        if day.weekday() < 5 and day not in holidays:
            count -= 1
    return day


def deadlines(aware, material=None, holidays=()):
    """`aware` and `material` are datetimes with a time zone."""
    for moment in (aware, material):
        if moment and moment.tzinfo is None:
            raise ValueError("add a time zone, such as 2026-12-01T09:00+00:00")
    if material and material < aware:
        raise ValueError("materiality cannot be decided before you knew")
    hours = lambda n: (aware + timedelta(hours=n)).isoformat(timespec="minutes")
    rows = [
        ("NIS2", "early warning", hours(24)),
        ("GDPR", "supervisory authority", hours(72)),
        ("NIS2", "incident notification", hours(72)),
        ("HIPAA", "affected individuals, latest", (aware.date() + timedelta(days=60)).isoformat()),
    ]
    if material:
        rows.insert(3, ("SEC", "Form 8-K Item 1.05", business_days(material.date(), 4, set(holidays)).isoformat()))
    return rows


def parse_time(text):
    return datetime.fromisoformat(text)


def parse_day(text):
    return date.fromisoformat(text)
