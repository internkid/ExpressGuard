import sys
from datetime import datetime, timezone

from backend.app.core.database import SessionLocal
from backend.app.models.analysis import Analysis
from backend.app.models.audit_event import AuditEvent
from backend.app.models.email_metadata import EmailMetadata
from backend.app.models.received_hop import ReceivedHop
from backend.app.models.timeline_event import TimelineEvent


FIXED_IN = (2, 1, 0)
ACTION = "TIMESTAMPS_NORMALIZED_UTC"


def version_tuple(value: str) -> tuple[int, ...]:
    try:
        return tuple(int(part) for part in value.split("."))
    except ValueError:
        return (0,)


def to_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def main() -> None:
    apply = "--apply" in sys.argv
    offset = datetime.now().astimezone().utcoffset()

    print(f"Local UTC offset on this machine: {offset}")
    print(f"Mode: {'APPLY' if apply else 'DRY RUN'}")

    with SessionLocal() as db:
        done = {
            row[0]
            for row in db.query(AuditEvent.analysis_id)
            .filter(AuditEvent.action == ACTION)
            .all()
        }

        targets = [
            analysis
            for analysis in db.query(Analysis).order_by(Analysis.id).all()
            if version_tuple(analysis.rule_version) < FIXED_IN
            and analysis.id not in done
        ]

        print(f"Analyses to convert: {len(targets)}")

        for analysis in targets:
            metadata = (
                db.query(EmailMetadata)
                .filter(EmailMetadata.analysis_id == analysis.id)
                .first()
            )
            hops = (
                db.query(ReceivedHop)
                .filter(ReceivedHop.analysis_id == analysis.id)
                .all()
            )
            events = (
                db.query(TimelineEvent)
                .filter(
                    TimelineEvent.analysis_id == analysis.id,
                    TimelineEvent.timestamp.isnot(None),
                )
                .all()
            )

            before = metadata.date if metadata else None
            after = to_utc(before)

            print(
                f"  #{analysis.id} v{analysis.rule_version}: "
                f"date {before} -> {after} | "
                f"hops={len(hops)} events={len(events)}"
            )

            if not apply:
                continue

            if metadata:
                metadata.date = after

            for hop in hops:
                hop.timestamp = to_utc(hop.timestamp)

            for event in events:
                event.timestamp = to_utc(event.timestamp)

            db.add(
                AuditEvent(
                    analysis_id=analysis.id,
                    action=ACTION,
                    actor="maintenance:backfill_utc_timestamps",
                    details=(
                        f"Converted email-derived timestamps from "
                        f"server-local time (UTC{offset}) to UTC."
                    ),
                )
            )

        if apply:
            db.commit()
            print("Committed.")
        else:
            print("Nothing written. Re-run with --apply to commit.")


if __name__ == "__main__":
    main()