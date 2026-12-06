def item_weight(weight_g: int, quantity: int) -> int:
    return weight_g * quantity


def total_weight(items: list[dict]) -> int:
    return sum(item_weight(i["weight_g"], i["quantity"]) for i in items)


def weight_by_category(items: list[dict]) -> dict[str, int]:
    result: dict[str, int] = {}
    for i in items:
        w = item_weight(i["weight_g"], i["quantity"])
        result[i["category"]] = result.get(i["category"], 0) + w
    return result