from backend.app.core.database import SessionLocal
from backend.app.services.rules.backfill_findings_v1_8 import (
    backfill_findings_v1_8,
)


def main() -> None:
    with SessionLocal() as db:
        updated = backfill_findings_v1_8(db)
        print(f"Updated {updated} finding row(s).")


if __name__ == "__main__":
    main()