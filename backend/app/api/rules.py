from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user_id
from backend.app.models.rule import Rule


router = APIRouter(
    prefix="/api/rules",
    tags=["Rule Catalog"],
)


@router.get("")
def list_rules(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    rules = (
        db.query(Rule)
        .order_by(Rule.category.asc(), Rule.code.asc())
        .all()
    )

    return {
        "rules": [
            {
                "id": rule.id,
                "code": rule.code,
                "name": rule.name,
                "category": rule.category,
                "description": rule.description,
                "weight": rule.weight,
                "enabled": rule.enabled,
                "version": rule.version,
            }
            for rule in rules
        ],
    }