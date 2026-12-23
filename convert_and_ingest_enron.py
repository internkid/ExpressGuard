from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from backend.app.core.database import SessionLocal
from backend.app.services.ingestion.ingestion_service import ingest_eml


MAX_EMAILS = 500
DEFAULT_USER_ID = 1
ROOT_DIR = Path(__file__).resolve().parent
SOURCE_CSV = ROOT_DIR / "emails.csv"
OUTPUT_DIR = ROOT_DIR / "enron_eml_files"


def configure_csv_field_limit() -> None:
    limit = sys.maxsize
    while True:
        try:
            csv.field_size_limit(limit)
            return
        except OverflowError:
            limit //= 2


def convert_messages(source: Path, output_dir: Path, limit: int) -> list[Path]:
    if limit <= 0:
        raise ValueError("max-emails must be greater than zero")
    if not source.is_file():
        raise FileNotFoundError(f"CSV source not found: {source}")

    output_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []

    with source.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames or "message" not in reader.fieldnames:
            raise ValueError("CSV must contain a 'message' column")

        for index, row in enumerate(reader, start=1):
            if len(generated) >= limit:
                break

            message = row.get("message")
            if not message or not message.strip():
                continue

            destination = output_dir / f"enron_{len(generated) + 1:05d}.eml"
            destination.write_text(message, encoding="utf-8", errors="replace")
            generated.append(destination)

            if len(generated) % 10 == 0 or len(generated) == limit:
                print(f"Converted {len(generated)}/{limit}...")

    print(f"Converted {len(generated)}/{limit} emails.")
    return generated


def ingest_messages(
    eml_files: list[Path],
    user_id: int = DEFAULT_USER_ID,
) -> None:
    total = len(eml_files)
    ingested = 0
    failed = 0

    with SessionLocal() as db:
        for path in eml_files:
            try:
                ingest_eml(
                    db=db,
                    data=path.read_bytes(),
                    user_id=user_id,
                )
                ingested += 1
            except Exception as exc:
                db.rollback()
                failed += 1
                print(f"Ingestion failed for {path.name}: {exc}")

            if (ingested + failed) % 10 == 0 or ingested + failed == total:
                print(
                    f"Ingested {ingested}/{total} "
                    f"(failed {failed})..."
                )

    print(
        f"Ingestion complete: {ingested}/{total} succeeded, "
        f"{failed} failed."
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert Enron CSV messages and ingest them into Express-Guard."
    )
    parser.add_argument(
        "--max-emails",
        type=int,
        default=MAX_EMAILS,
        help=f"Maximum emails to convert and ingest (default: {MAX_EMAILS})",
    )
    parser.add_argument(
        "--user-id",
        type=int,
        default=DEFAULT_USER_ID,
        help=f"Express-Guard user ID (default: {DEFAULT_USER_ID})",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    configure_csv_field_limit()
    eml_files = convert_messages(
        SOURCE_CSV,
        OUTPUT_DIR,
        args.max_emails,
    )
    ingest_messages(eml_files, args.user_id)


if __name__ == "__main__":
    main()
