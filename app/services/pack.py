def pack_summary(gear_g: int, food_g: int, water_g: int) -> dict:
    total = gear_g + food_g + water_g
    consumable = food_g + water_g

    warnings = []
    if total >= 20000:
        warnings.append("총 배낭 무게가 20kg 이상입니다. 장비/식량 경량화를 검토하세요.")
    elif total >= 15000:
        warnings.append("총 배낭 무게가 15kg 이상입니다. 무거운 편입니다.")

    return {
        "gear_g": gear_g,
        "food_g": food_g,
        "water_g": water_g,
        "base_weight_g": gear_g,  # 소모품(식량, 물) 제외 무게
        "consumable_g": consumable,
        "total_g": total,
        "total_kg": round(total / 1000, 2),
        "warnings": warnings,
    }