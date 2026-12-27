from flask import Flask, jsonify, render_template, request

from project_ai.data import JsonRepository
from project_ai.models import BaseAssessor, Building, Upgrade

app = Flask(__name__)
repository = JsonRepository()
assessor = BaseAssessor()

BUILDINGS = [
    Building("مولد دخل", 500, 8, 1),
    Building("مخزن دفاعي", 1200, 3, 2),
    Building("حصن متقدم", 2500, 5, 3),
]
UPGRADES = [
    Upgrade("ترقية المولد", 700, 1),
    Upgrade("ترقية القاعدة", 1800, 2),
    Upgrade("درع متقدم", 3000, 3),
]


@app.get("/")
def dashboard():
    return render_template("index.html")


@app.get("/api/state")
def get_state():
    state = repository.load()
    balance = int(state.get("balance", 0))
    return jsonify({
        **state,
        "buildings": assessor.recommend_buildings(balance, BUILDINGS),
        "upgrades": assessor.recommend_upgrades(balance, UPGRADES),
    })


@app.post("/api/state")
def update_state():
    body = request.get_json(silent=True) or {}
    state = {
        "balance": max(0, int(body.get("balance", 0))),
        "income": max(0, int(body.get("income", 0))),
        "missiles": max(0, int(body.get("missiles", 0))),
    }
    repository.save(state)
    return jsonify({"ok": True, **state})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
