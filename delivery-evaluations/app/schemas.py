from pydantic import BaseModel, ConfigDict, Field

class EvaluationBase(BaseModel):
    supplier_id: int = Field(gt=0)
    rating: int = Field(ge=1, le=5, strict=True)
    comment: str | None = Field(default=None, max_length=2000)

class EvaluationCreate(EvaluationBase):
    pass

class EvaluationRead(EvaluationBase):
    id: int
    model_config = ConfigDict(from_attributes=True)