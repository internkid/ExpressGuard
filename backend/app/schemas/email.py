from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EmailCreate(BaseModel):
    user_id: int
    sender: str
    recipient: str
    subject: str
    body: str


class EmailResponse(BaseModel):
    id: int
    user_id: int
    sender: str
    recipient: str
    subject: str
    body: str
    received_at: datetime

    model_config = ConfigDict(from_attributes=True)
