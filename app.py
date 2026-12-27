from flask import Flask, jsonify, render_template, request

from project_ai.data import JsonRepository
from project_ai.recommender import recommendations

app = Flask(__name__)
repository = JsonRepository()


@app.get("/")
def dashboard():
    return render_template("index.html")


@app.get("/api/state")
def get_state():
    state = repository.load()
    return jsonify({**state, "recommendations": recommendations(state)})


@app.put("/api/state")
def update_state():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "أرسل بيانات JSON صحيحة."}), 400
    try:
        state = repository.validate_and_merge(body)
    except (TypeError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400
    repository.save(state)
    return jsonify({**state, "recommendations": recommendations(state)})


if __name__ == "__main__":
    # Standalone local prototype, not an in-game overlay or integration.
    app.run(host="127.0.0.1", port=5000, debug=False)
