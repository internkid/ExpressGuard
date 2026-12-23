from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.core.database import get_db


def check_database(db: Session) -> bool:
    db.execute(text("SELECT 1"))
    return True
