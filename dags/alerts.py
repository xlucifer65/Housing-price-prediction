"""Microsoft Teams alerting for the ingestion DAG.

`build_dq_alert(...)` builds a Teams MessageCard payload (pure, unit-testable).
`post_alert(webhook_url, payload)` POSTs it. The DAG only alerts on medium/high
criticality (see `ingestion_utils.should_alert`) to avoid alert fatigue.
"""
from __future__ import annotations

from typing import Dict

import requests

# criticality → MessageCard theme colour
_COLOURS = {"high": "D7301F", "medium": "FC8D59", "low": "FEE08B", "none": "1A9850"}


def build_dq_alert(criticality: str, stats: Dict, file_name: str, report_url: str) -> Dict:
    """Build a Teams MessageCard for a data-quality issue.

    Contains: criticality, a per-category error summary, the file name, and a
    clickable link to the Great Expectations Data Docs report (served by nginx).
    """
    facts = [
        {"name": "Criticality", "value": criticality.upper()},
        {"name": "File", "value": file_name},
        {"name": "Rows", "value": f"{stats['invalid_rows']}/{stats['total_rows']} invalid"},
        {"name": "Completeness", "value": str(stats["completeness_errors"])},
        {"name": "Validity", "value": str(stats["validity_errors"])},
        {"name": "Consistency", "value": str(stats["consistency_errors"])},
        {"name": "Schema", "value": str(stats["schema_errors"])},
        {"name": "Type", "value": str(stats["type_errors"])},
    ]
    return {
        "@type": "MessageCard",
        "@context": "http://schema.org/extensions",
        "themeColor": _COLOURS.get(criticality, "808080"),
        "summary": f"Data Quality Alert: {criticality} on {file_name}",
        "sections": [{
            "activityTitle": f"⚠️ Data Quality Alert — {criticality.upper()}",
            "activitySubtitle": file_name,
            "facts": facts,
            "markdown": True,
        }],
        "potentialAction": [{
            "@type": "OpenUri",
            "name": "View Data Docs report",
            "targets": [{"os": "default", "uri": report_url}],
        }],
    }


def post_alert(webhook_url: str, payload: Dict, timeout: int = 10) -> int:
    """POST the payload to a Teams incoming webhook. Returns the HTTP status code."""
    resp = requests.post(webhook_url, json=payload, timeout=timeout)
    resp.raise_for_status()
    return resp.status_code
