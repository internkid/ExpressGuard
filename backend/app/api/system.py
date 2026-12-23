from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.services.database_service import check_database

router = APIRouter(prefix="/api/system", tags=["System"])


@router.get("/database")
def database_health(db: Session = Depends(get_db)):
    check_database(db)

    return {
        "status": "healthy",
        "database": "connected"
    }
