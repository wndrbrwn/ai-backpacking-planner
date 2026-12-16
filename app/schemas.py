from pydantic import BaseModel, Field
from typing import Literal
from datetime import date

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


class TripCreate(BaseModel):
    name: str = Field(min_length=1)
    course: str = ""

    start_date: date | None = None
    end_date: date | None = None

    days: int | None = Field(default=None, ge=1, le=365)
    people: int = Field(default=1, ge=1)
    season: Literal["spring", "summer", "autumn", "winter"] | None = None
    water_sources: str = ""


class TripUpdate(BaseModel):
    name: str | None = None
    course: str | None = None

    start_date: date | None = None
    end_date: date | None = None

    days: int | None = Field(default=None, ge=1, le=365)
    people: int | None = Field(default=None, ge=1)
    season: Literal["spring", "summer", "autumn", "winter"] | None = None
    water_sources: str | None = None


class Trip(TripCreate):
    id: int


class MealInfo(BaseModel):
    kcal: int
    weight_g: int


class FoodPlan(BaseModel):
    planned_days: int
    per_person_per_day_kcal: int
    per_person_per_day_g: int
    meals_per_day: dict[str, MealInfo]
    total_kcal: int
    total_weight_g: int
    total_weight_kg: float


class WaterPlan(BaseModel):
    daily_need_l_per_person: float
    total_need_l: float
    carry_l_per_person: float
    carry_l_total: float
    carry_weight_g: int
    purification_needed: bool
    warnings: list[str]


class PackSummary(BaseModel):
    gear_g: int
    food_g: int
    water_g: int
    base_weight_g: int
    consumable_g: int
    total_g: int
    total_kg: float
    warnings: list[str]


class MissingItem(BaseModel):
    name: str
    category: str
    reason: str
    priority: Literal["essential", "recommended", "optional"]


class AIChecklist(BaseModel):
    summary: str
    missing_items: list[MissingItem]
    tips: list[str] = []