SEASON_WATER_L = {"spring": 2.5, "summer": 3.0, "autumn": 2.5, "winter": 2.0}  # 1인 1일 음용
COOKING_L_PER_DAY = 0.5  # 1인 1일 조리용
MAX_CARRY_L_PER_PERSON = 6.0


def water_plan(days: int, people: int, season: str, has_source: bool) -> dict:
    daily_per_person = SEASON_WATER_L[season] + COOKING_L_PER_DAY
    total_need_l = daily_per_person * people * days

    if has_source:
        # 수원이 있으면 반나절치(최소 1L)만 들고 가면서 중간에 보충
        carry_per_person = max(1.0, daily_per_person * 0.5)
    else:
        # 수원이 없으면 전 일정치를 들고 가야 함
        carry_per_person = daily_per_person * days

    carry_total_l = carry_per_person * people

    warnings = []
    if not has_source and carry_per_person > MAX_CARRY_L_PER_PERSON:
        warnings.append(
            f"수원이 없어 1인당 {carry_per_person:.1f}L를 들어야 합니다. "
            "코스 변경 또는 수원 확보를 검토하세요."
        )
    if has_source:
        warnings.append("수원 물은 정수(필터/정수정제)해서 마시세요.")

    return {
        "daily_need_l_per_person": round(daily_per_person, 1),
        "total_need_l": round(total_need_l, 1),
        "carry_l_per_person": round(carry_per_person, 1),
        "carry_l_total": round(carry_total_l, 1),
        "carry_weight_g": round(carry_total_l * 1000),  # 물 1L ≈ 1000g
        "purification_needed": has_source,
        "warnings": warnings,
    }