from datetime import datetime


DATE_MISMATCH_THRESHOLD_SECONDS = 3600
LONG_DELAY_THRESHOLD_SECONDS = 3600


def _safe_timestamp(value) -> datetime | None:
    return value if isinstance(value, datetime) else None


def generate_timeline_events(
    parsed_email: dict,
    rule_results,
) -> list[dict]:
    """
    Builds TimelineEvent-shaped dicts from the ingestion event, every
    parsed Received hop (flagging unusually long delays), a
    Date-header vs first-hop timestamp mismatch if present, and every
    fired finding. Findings carry no timestamp - they sort after
    timed events since Postgres puts NULLs last on ascending order.
    """

    events: list[dict] = []

    metadata = parsed_email.get("metadata", {})
    header_date = _safe_timestamp(metadata.get("date"))

    events.append(
        {
            "timestamp": header_date,
            "title": "Email ingested",
            "description": "EML file was parsed locally by Express-Guard.",
            "category": "ingestion",
        }
    )

    received_hops = parsed_email.get("received_hops", [])

    for hop in received_hops:
        hop_timestamp = _safe_timestamp(hop.get("timestamp"))
        delay = hop.get("delay_seconds")

        description = (
            f"From: {hop.get('parsed_from') or 'unknown'} | "
            f"By: {hop.get('parsed_by') or 'unknown'}"
        )

        if delay is not None:
            description += f" | Delay to next hop: {round(delay)}s"

        events.append(
            {
                "timestamp": hop_timestamp,
                "title": f"Mail relay hop {hop.get('hop_index')}",
                "description": description,
                "category": "routing",
            }
        )

        if delay is not None and delay >= LONG_DELAY_THRESHOLD_SECONDS:
            events.append(
                {
                    "timestamp": hop_timestamp,
                    "title": "Unusual routing delay",
                    "description": (
                        f"Hop {hop.get('hop_index')} shows a delay of "
                        f"{round(delay)}s, exceeding the "
                        f"{LONG_DELAY_THRESHOLD_SECONDS}s baseline."
                    ),
                    "category": "anomaly",
                }
            )

    if header_date and received_hops:
        first_hop_timestamp = _safe_timestamp(
            received_hops[0].get("timestamp")
        )

        if first_hop_timestamp:
            drift = abs(
                (header_date - first_hop_timestamp).total_seconds()
            )

            if drift >= DATE_MISMATCH_THRESHOLD_SECONDS:
                events.append(
                    {
                        "timestamp": header_date,
                        "title": "Date header inconsistency",
                        "description": (
                            f"Date header differs from the first "
                            f"Received hop timestamp by "
                            f"{round(drift)}s."
                        ),
                        "category": "anomaly",
                    }
                )

    for finding in rule_results:
        events.append(
            {
                "timestamp": None,
                "title": finding.code,
                "description": finding.evidence_text,
                "category": finding.category,
            }
        )

    return events