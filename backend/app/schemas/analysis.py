from datetime import datetime

from pydantic import BaseModel


class AnalysisResponse(BaseModel):
    id: int
    display_number: int
    user_id: int
    sha256: str
    score: int
    risk_band: str
    rule_version: str
    created_at: datetime
