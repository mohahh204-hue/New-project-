def recommendations(state):
    """Produce advisory suggestions only; never invokes game actions."""
    balance = max(0, int(state.get("balance", 0)))
    items = []
    for building in state.get("buildings", []):
        price = int(building.get("price", 0))
        if price <= balance:
            income = int(building.get("income_per_minute", 0))
            payback = round(price / income, 1) if income else None
            items.append({
                "type": "building", "name": building["name"], "price": price,
                "priority": int(building.get("priority", 99)),
                "detail": f"دخل متوقع +{income} / دقيقة" if income else "مبنى — راجع فائدته داخل اللعبة",
                "payback_minutes": payback,
            })
    needed = max(0, int(state.get("missile_target", 0)) - int(state.get("missile_count", 0)))
    missile_price = int(state.get("missile_price", 0))
    affordable = min(needed, balance // missile_price) if missile_price else 0
    if affordable:
        count = int(state.get("missile_count", 0))
        items.append({
            "type": "missile", "name": f"صواريخ دفاعية × {affordable}",
            "price": affordable * missile_price, "priority": 2,
            "detail": f"اقتراح للوصول من {count} إلى {count + affordable} صاروخًا (الهدف {state.get('missile_target', 0)})",
            "payback_minutes": None,
        })
    for upgrade in state.get("upgrades", []):
        price = int(upgrade.get("price", 0))
        if price <= balance:
            items.append({
                "type": "upgrade", "name": upgrade["name"], "price": price,
                "priority": int(upgrade.get("priority", 99)),
                "detail": "ترقية مقترحة؛ تحقق من متطلباتها وتكلفتها داخل اللعبة.",
                "payback_minutes": None,
            })
    items.sort(key=lambda item: (item["priority"], item["payback_minutes"] is None, item["payback_minutes"] or 0))
    return items[:8]
