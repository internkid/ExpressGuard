from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.email import Email
from backend.app.schemas.email import EmailCreate, EmailResponse

router = APIRouter(prefix="/api/emails", tags=["Emails"])


@router.post("/", response_model=EmailResponse)
def create_email(
    email_data: EmailCreate,
    db: Session = Depends(get_db)
):
    email = Email(**email_data.model_dump())

    db.add(email)
    db.commit()
    db.refresh(email)

    return email


@router.get("/{email_id}", response_model=EmailResponse)
def get_email(
    email_id: int,
    db: Session = Depends(get_db)
):
    email = db.get(Email, email_id)

    if email is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found"
        )

    return email
