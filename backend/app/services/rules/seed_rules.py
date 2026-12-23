from sqlalchemy.orm import Session

from backend.app.models.rule import Rule
from backend.app.services.rules.rule_catalog import RULE_CATALOG
from backend.app.services.rules.version import RULESET_VERSION


def seed_rules(db: Session) -> int:
    """
    Idempotently upserts the rule catalog into the rules table.
    Safe to run multiple times - existing rows are updated in place
    by code, not duplicated. Returns the number of rows written.
    """

    existing_by_code = {
        rule.code: rule
        for rule in db.query(Rule).all()
    }

    written = 0

    for entry in RULE_CATALOG:
        existing = existing_by_code.get(entry["code"])

        if existing:
            existing.name = entry["name"]
            existing.category = entry["category"]
            existing.description = entry["description"]
            existing.weight = entry["weight"]
            existing.enabled = True
            existing.version = RULESET_VERSION
        else:
            db.add(
                Rule(
                    code=entry["code"],
                    name=entry["name"],
                    category=entry["category"],
                    description=entry["description"],
                    weight=entry["weight"],
                    enabled=True,
                    version=RULESET_VERSION,
                )
            )

        written += 1

    db.commit()

    return written