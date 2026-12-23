from pydantic import BaseModel, ConfigDict


class RuleResponse(BaseModel):
    id: int
    code: str
    name: str
    category: str
    description: str | None
    weight: float
    enabled: bool
    version: str

    model_config = ConfigDict(from_attributes=True)