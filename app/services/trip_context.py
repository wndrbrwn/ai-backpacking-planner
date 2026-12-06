from app.services.food import food_plan
from app.services.pack import pack_summary
from app.services.water import water_plan
from app.services.weight import total_weight


def build_context(trip: dict, gear_rows: list[dict], emergency_days: int = 1) -> dict:
    food = food_plan(trip["days"], trip["people"], trip["season"], emergency_days)
    has_source = bool(trip["water_sources"].strip())
    water = water_plan(trip["days"], trip["people"], trip["season"], has_source)

    gear_g = total_weight(gear_rows)
    food_g = food["per_person_per_day_g"] * food["planned_days"]
    water_g = round(water["carry_l_per_person"] * 1000)

    return {
        "trip": {
            "name": trip["name"],
            "course": trip["course"],
            "days": trip["days"],
            "people": trip["people"],
            "season": trip["season"],
            "water_sources": trip["water_sources"],
        },
        "gear": [
            {
                "name": g["name"],
                "category": g["category"],
                "weight_g": g["weight_g"],
                "quantity": g["quantity"],
            }
            for g in gear_rows
        ],
        "food": {
            "per_person_per_day_kcal": food["per_person_per_day_kcal"],
            "total_weight_g_per_person": food_g,
        },
        "water": {
            "carry_l_per_person": water["carry_l_per_person"],
            "purification_needed": water["purification_needed"],
        },
        "pack": pack_summary(gear_g, food_g, water_g),
    }