import json
from pathlib import Path
from threading import RLock

DEFAULT_STATE = {
    "balance": 5000,
    "income_per_minute": 120,
    "missile_count": 2,
    "missile_target": 4,
    "missile_price": 600,
    "buildings": [
        {"name": "مولّد دخل (مثال)", "price": 500, "income_per_minute": 40, "priority": 1},
        {"name": "مركز عمليات (مثال)", "price": 1400, "income_per_minute": 70, "priority": 2},
        {"name": "تحصين القاعدة (مثال)", "price": 1800, "income_per_minute": 0, "priority": 3},
    ],
    "upgrades": [
        {"name": "ترقية إنتاج الدخل (مثال)", "price": 900, "priority": 1},
        {"name": "ترقية دفاع القاعدة (مثال)", "price": 1600, "priority": 2},
    ],
    "last_updated": None,
}


class JsonRepository:
    """Stores user-entered values locally; replaceable with a documented official adapter."""

    def __init__(self, path="data/state.json"):
        self.path = Path(path)
        self.lock = RLock()

    def load(self):
        with self.lock:
            if not self.path.exists():
                return json.loads(json.dumps(DEFAULT_STATE, ensure_ascii=False))
            with self.path.open(encoding="utf-8") as file:
                saved = json.load(file)
            merged = json.loads(json.dumps(DEFAULT_STATE, ensure_ascii=False))
            merged.update(saved)
            return merged

    def validate_and_merge(self, updates):
        state = self.load()
        for key in ("balance", "income_per_minute", "missile_count", "missile_target", "missile_price"):
            if key in updates:
                value = updates[key]
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValueError(f"القيمة {key} يجب أن تكون عدداً صحيحاً غير سالب.")
                state[key] = value
        state["last_updated"] = __import__("datetime").datetime.now().astimezone().isoformat(timespec="minutes")
        return state

    def save(self, state):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_suffix(".tmp")
        with self.lock:
            with temp_path.open("w", encoding="utf-8") as file:
                json.dump(state, file, ensure_ascii=False, indent=2)
            temp_path.replace(self.path)
