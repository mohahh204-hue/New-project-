def recommendations(state):
    """Return advice only. This function never performs purchases or game actions."""
    balance = max(0, int(state.get("balance", 0)))
    items = []
    for building in state.get("buildings", []):
        price = int(building.get("price", 0))
        if price <= balance:
            income = int(building.get("income_per_minute", 0))
            payback = round(price / income, 1) if income > 0 else None
            items.append({
                "type": "building",
                "name": building.get("name", "مبنى"),
                "price": price,
                "priority": int(building.get("priority", 99)),
                "detail": f"دخل متوقع +{income} / دقيقة" if income else "تحصين/مرفق",
                "payback_minutes": payback,
            })
    items.sort(key=lambda item: (item["priority"], item["payback_minutes"] is None, item["payback_minutes"] or 0))

    target = int(state.get("missile_target", 0))
    count = int(state.get("missile_count", 0))
    missile_price = int(state.get("missile_price", 0))
    needed = max(0, target - count)
    affordable = min(needed, balance // missile_price) if missile_price > 0 else 0
    if affordable:
        items.append({
            "type": "missile",
            "name": f"صواريخ دفاعية × {affordable}",
            "price": affordable * missile_price,
            "priority": 2,
            "detail": f"للوصول من {count} إلى {count + affordable} (الهدف {target})",
            "payback_minutes": None,
        })

    for upgrade in sorted(state.get("upgrades", []), key=lambda item: int(item.get("priority", 99))):
        price = int(upgrade.get("price", 0))
        if price <= balance:
            items.append({
                "type": "upgrade",
                "name": upgrade.get("name", "ترقية"),
                "price": price,
                "priority": int(upgrade.get("priority", 99)),
                "detail": "ترقية مقترحة — تحقق من متطلباتها داخل اللعبة",
                "payback_minutes": None,
            })

    items.sort(key=lambda item: (item["priority"], item["price"]))
    return items[:8]
