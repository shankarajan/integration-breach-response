import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

from breach_scope.clock import business_days, deadlines
from breach_scope.scope import scope

INVENTORY = {
    "systems": {n: {"platform": "p", "data": d} for n, d in
                {"a": "internal", "b": "confidential", "c": "restricted", "d": "internal"}.items()},
    "integrations": {
        "ab": {"from": "a", "to": "b", "auth": "secret", "credential": "k1", "logged": True},
        "bc": {"from": "b", "to": "c", "auth": "secret", "credential": "k2"},
        "cb": {"from": "c", "to": "b", "auth": "federated", "logged": True},
        "dc": {"from": "d", "to": "c", "auth": "secret", "credential": "k1", "logged": True},
    },
}


def names(rows):
    return [row[0] for row in rows]


def test_from_a_system_follows_links_and_stops_on_loops():
    result = scope(INVENTORY, "a")
    assert [(s[0], s[3]) for s in result["systems"]] == [("a", 0), ("c", 1), ("b", 1)]
    # dc is included because it shares a credential with ab
    assert names(result["revoke"]) == ["dc", "ab", "bc", "cb"]
    assert result["no_logs"] == ["bc"]


def test_shared_credential_reaches_both_targets_most_sensitive_first():
    for start in ("k1", "ab"):
        result = scope(INVENTORY, start)
        assert names(result["revoke"])[:2] == ["dc", "ab"]
        assert set(names(result["systems"])) == {"b", "c"}


def test_system_with_no_links():
    alone = {"systems": {"x": {"platform": "p", "data": "public"}}, "integrations": {}}
    assert scope(alone, "x")["revoke"] == []


def test_unknown_names():
    with pytest.raises(ValueError):
        scope(INVENTORY, "zzz")
    broken = {"systems": {"a": {}}, "integrations": {"x": {"from": "a", "to": "gone"}}}
    with pytest.raises(ValueError):
        scope(broken, "a")


@pytest.mark.parametrize("start,holidays,expected", [
    (date(2026, 12, 7), [], date(2026, 12, 11)),
    (date(2026, 12, 10), [], date(2026, 12, 16)),
    (date(2026, 12, 23), [date(2026, 12, 25)], date(2026, 12, 30)),
])
def test_business_days(start, holidays, expected):
    assert business_days(start, 4, set(holidays)) == expected


def test_deadlines():
    aware = datetime(2026, 12, 4, 17, 30, tzinfo=timezone.utc)
    rows = {(law, what): when for law, what, when in deadlines(aware, aware)}
    assert rows["GDPR", "supervisory authority"] == "2026-12-07T17:30+00:00"
    assert rows["NIS2", "early warning"] == "2026-12-05T17:30+00:00"
    assert rows["HIPAA", "affected individuals, latest"] == "2027-02-02"
    assert rows["SEC", "Form 8-K Item 1.05"] == "2026-12-10"
    assert "SEC" not in {law for law, *_ in deadlines(aware)}


def test_time_zone_and_order_are_required():
    with pytest.raises(ValueError):
        deadlines(datetime(2026, 12, 1))
    with pytest.raises(ValueError):
        deadlines(datetime(2026, 12, 2, tzinfo=timezone.utc), datetime(2026, 12, 1, tzinfo=timezone.utc))


def test_command_line():
    def cli(*args):
        return subprocess.run([sys.executable, "-m", "breach_scope", *args], capture_output=True, text=True)
    done = cli("scope", "examples/inventory.json", "--compromised", "chat-widget")
    assert done.returncode == 0
    assert "servicenow" in done.stdout
    assert cli("scope", "examples/inventory.json", "--compromised", "nope").returncode == 2
    assert cli("clock", "--aware", "2026-12-04T17:30+00:00").returncode == 0
    assert cli("clock", "--aware", "yesterday").returncode == 2


def test_templates_exist():
    assert len(list(Path("templates").glob("*.md"))) == 4
