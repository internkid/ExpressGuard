from sqlalchemy.orm import Session

from backend.app.models.analysis import Analysis
from backend.app.services.rules.scoring import get_risk_band


def backfill_risk_bands(db: Session) -> list[tuple[int, str, str]]:
    """
    Recomputes risk_band for every existing Analysis row from its
    stored score, using the CURRENT get_risk_band logic. Does not
    touch score itself - only the band label derived from it.

    Returns a list of (analysis_id, old_band, new_band) for every
    row that actually changed, so the caller can see what moved.
    """

    changes: list[tuple[int, str, str]] = []

    analyses = db.query(Analysis).all()

    for analysis in analyses:
        old_band = analysis.risk_band
        new_band = get_risk_band(analysis.score)

        if old_band != new_band:
            analysis.risk_band = new_band
            changes.append((analysis.id, old_band, new_band))

    db.commit()

    return changes