"""Unit tests for the Teams alert builder (CI: pytest)."""
from dags.alerts import build_dq_alert

STATS = {
    "total_rows": 11, "invalid_rows": 11,
    "completeness_errors": 4, "validity_errors": 8,
    "consistency_errors": 5, "schema_errors": 0, "type_errors": 42,
}


def test_alert_has_summary_and_criticality():
    card = build_dq_alert("high", STATS, "batch_0001.csv", "http://localhost:8081/index.html")
    assert card["@type"] == "MessageCard"
    assert "high" in card["summary"]
    facts = {f["name"]: f["value"] for f in card["sections"][0]["facts"]}
    assert facts["Criticality"] == "HIGH"
    assert facts["File"] == "batch_0001.csv"
    assert facts["Validity"] == "8"


def test_alert_includes_clickable_report_link():
    card = build_dq_alert("medium", STATS, "f.csv", "http://localhost:8081/index.html")
    action = card["potentialAction"][0]
    assert action["@type"] == "OpenUri"
    assert action["targets"][0]["uri"].endswith("/index.html")


def test_theme_colour_varies_by_criticality():
    high = build_dq_alert("high", STATS, "f.csv", "u")["themeColor"]
    medium = build_dq_alert("medium", STATS, "f.csv", "u")["themeColor"]
    assert high != medium
