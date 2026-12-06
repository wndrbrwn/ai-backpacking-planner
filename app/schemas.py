from pydantic import BaseModel, Field


class GearCreate(BaseModel):
    name: str = Field(min_length=1)
    category: str = Field(min_length=1)  # 예: 텐트, 침낭, 조리, 의류, 기타
    weight_g: int = Field(ge=0)
    quantity: int = Field(default=1, ge=1)


class GearUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    weight_g: int | None = Field(default=None, ge=0)
    quantity: int | None = Field(default=None, ge=1)


class Gear(GearCreate):
    id: int


class WeightSummary(BaseModel):
    total_g: int
    total_kg: float
    by_category_g: dict[str, int]