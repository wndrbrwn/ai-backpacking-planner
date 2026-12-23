SEASON_KCAL = {"spring": 2500, "summer": 2300, "autumn": 2500, "winter": 3000}
KCAL_PER_G = 4.5  # 건조/가공 백패킹 식량 평균 에너지 밀도
EMERGENCY_DAYS = 1  # 기본 예비 식량 일수
MEAL_RATIO = {"breakfast": 0.25, "lunch": 0.25, "dinner": 0.30, "snack": 0.20}


def daily_kcal(season: str) -> int:
    return SEASON_KCAL[season]


def food_plan(
    days: int, people: int, season: str, emergency_days: int = EMERGENCY_DAYS
) -> dict:
    per_day_kcal = daily_kcal(season)
    planned_days = days + emergency_days
    total_kcal = per_day_kcal * people * planned_days

    return {
        "planned_days": planned_days,
        "per_person_per_day_kcal": per_day_kcal,
        "per_person_per_day_g": round(per_day_kcal / KCAL_PER_G),
        "meals_per_day": {
            meal: {
                "kcal": round(per_day_kcal * ratio),
                "weight_g": round(per_day_kcal * ratio / KCAL_PER_G),
            }
            for meal, ratio in MEAL_RATIO.items()
        },
        "total_kcal": total_kcal,
        "total_weight_g": round(total_kcal / KCAL_PER_G),
        "total_weight_kg": round(total_kcal / KCAL_PER_G / 1000, 2),
    }