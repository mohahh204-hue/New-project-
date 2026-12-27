import json
from datetime import datetime
from pathlib import Path
from threading import RLock

DEFAULT_STATE = {
    "balance": 0,
    "income_per_minute": 0,
    "missile_count": 0,
    "missile_target": 0,
    "missile_price": 0,
    "buildings": [],
    "upgrades": [],
    "has_user_data": False,
    "last_updated": None,
}


class JsonRepository:
    """Local manual-input storage. No connection to Roblox or game controls."""

    NUMBER_FIELDS = ("balance", "income_per_minute", "missile_count", "missile_target", "missile_price")
    LIST_FIELDS = ("buildings", "upgrades")

    def __init__(self, path="data/state.json"):
        self.path = Path(path)
        self.lock = RLock()

    def load(self):
        with self.lock:
            if not self.path.exists():
                return dict(DEFAULT_STATE)
            with self.path.open(encoding="utf-8") as file:
                saved = json.load(file)
            state = {**DEFAULT_STATE, **saved}
            return state

    @staticmethod
    def _validate_items(items, field):
        if not isinstance(items, list) or len(items) > 100:
            raise ValueError(f"قائمة {field} غير صالحة (الحد الأقصى 100 عنصر).")
        clean = []
        for item in items:
            if not isinstance(item, dict):
                raise ValueError(f"عنصر غير صالح في {field}.")
            name = item.get("name")
            if not isinstance(name, str) or not name.strip() or len(name) > 80:
                raise ValueError("أدخل اسمًا من 1 إلى 80 حرفًا لكل عنصر.")
            row = {"name": name.strip()}
            for key in ("price", "priority"):
                value = item.get(key, 0)
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValueError(f"قيمة {key} يجب أن تكون عددًا صحيحًا غير سالب.")
                row[key] = value
            if field == "buildings":
                income = item.get("income_per_minute", 0)
                if isinstance(income, bool) or not isinstance(income, int) or income < 0:
                    raise ValueError("دخل المبنى يجب أن يكون عددًا صحيحًا غير سالب.")
                row["income_per_minute"] = income
            clean.append(row)
        return clean

    def validate_and_merge(self, updates):
        if not isinstance(updates, dict):
            raise ValueError("أرسل بيانات JSON صحيحة.")
        state = self.load()
        for key in self.NUMBER_FIELDS:
            if key in updates:
                value = updates[key]
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValueError(f"القيمة {key} يجب أن تكون عددًا صحيحًا غير سالب.")
                state[key] = value
        for key in self.LIST_FIELDS:
            if key in updates:
                state[key] = self._validate_items(updates[key], key)
        state["has_user_data"] = True
        state["last_updated"] = datetime.now().astimezone().isoformat(timespec="minutes")
        return state

    def save(self, state):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_suffix(".tmp")
        with self.lock:
            with temp_path.open("w", encoding="utf-8") as file:
                json.dump(state, file, ensure_ascii=False, indent=2)
            temp_path.replace(self.path)
