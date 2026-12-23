from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.limiter import limiter
from backend.app.core.security import get_current_user_id
from backend.app.services.ingestion.eml_parser import MAX_EML_SIZE
from backend.app.services.ingestion.ingestion_service import ingest_eml


router = APIRouter(
    prefix="/api/ingestion",
    tags=["EML Ingestion"],
)

CHUNK_SIZE = 1024 * 1024


@router.post("/eml")
@limiter.limit("10/minute")
async def upload_eml(
    request: Request,
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    if not file.filename.lower().endswith(".eml"):
        raise HTTPException(
            status_code=400,
            detail="Only .eml files are accepted",
        )

    chunks = []
    total_bytes = 0

    while True:
        chunk = await file.read(CHUNK_SIZE)

        if not chunk:
            break

        total_bytes += len(chunk)

        if total_bytes > MAX_EML_SIZE:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"EML file exceeds maximum size of "
                    f"{MAX_EML_SIZE // (1024 * 1024)} MB"
                ),
            )

        chunks.append(chunk)

    data = b"".join(chunks)

    try:
        analysis = ingest_eml(
            db=db,
            data=data,
            user_id=user_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception:
        db.rollback()
        raise

    return {
        "message": "EML processed successfully",
        "analysis_id": analysis.id,
        "sha256": analysis.sha256,
        "score": analysis.score,
        "risk_band": analysis.risk_band,
        "rule_version": analysis.rule_version,
        "uploaded_by": user_id,
    }