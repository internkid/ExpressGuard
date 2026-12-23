from backend.app.core.database import SessionLocal
from backend.app.services.rules.backfill_risk_bands import backfill_risk_bands


def main() -> None:
    with SessionLocal() as db:
        changes = backfill_risk_bands(db)

        if not changes:
            print("No rows needed updating.")
            return

        print(f"Updated {len(changes)} row(s):")

        for analysis_id, old_band, new_band in changes:
            print(f"  analysis_id={analysis_id}: {old_band} -> {new_band}")


if __name__ == "__main__":
    main()