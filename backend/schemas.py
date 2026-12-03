from datetime import date
from pydantic import BaseModel, Field, field_validator


SUPPORTED_MATERIALS = {
    "Iron", "Steel", "Plastic", "Paper", "Aluminium", "Copper", "Cardboard"
}


class PredictionRequest(BaseModel):
    material: str = Field(..., description="Material category")
    weight_kg: float = Field(..., gt=0, le=100000)
    observation_date: date | None = None

    @field_validator("material")
    @classmethod
    def validate_material(cls, value: str) -> str:
        value = value.strip().title()
        if value not in SUPPORTED_MATERIALS:
            raise ValueError(f"Material must be one of: {', '.join(sorted(SUPPORTED_MATERIALS))}")
        return value


class PredictionResponse(BaseModel):
    material: str
    weight_kg: float
    predicted_price_per_kg_inr: float
    estimated_total_value_inr: float
    source_scope: str
    limitations: list[str]


class BatchPredictionRequest(BaseModel):
    items: list[PredictionRequest] = Field(..., min_length=1, max_length=50)


class BatchPredictionResponse(BaseModel):
    items: list[PredictionResponse]
    total_estimated_value_inr: float

