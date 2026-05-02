import hashlib
import os
import sys

from flask import Flask, jsonify, request, send_from_directory

from db.database import execute_query, init_db, save_record
from src.intent import detect_intent
from src.parser import parse_business_text
from src.query import generate_sql

DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-v4-flash"
DEFAULT_MANAGER_PIN = "888888"

app = Flask(__name__, static_folder="static", static_url_path="")

API_KEY = os.environ.get("OPENAI_API_KEY", "sk-a834619716c7475a856b7fa86428cc1d")
BASE_URL = os.environ.get("OPENAI_BASE_URL", DEFAULT_BASE_URL)
MODEL = os.environ.get("MODEL", DEFAULT_MODEL)
MANAGER_PIN = os.environ.get("MANAGER_PIN", DEFAULT_MANAGER_PIN)


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/verify-pin", methods=["POST"])
def verify_pin():
    data = request.get_json(force=True)
    pin = data.get("pin", "")
    if pin == MANAGER_PIN:
        return jsonify({"valid": True})
    return jsonify({"valid": False}), 403


@app.route("/api/query", methods=["POST"])
def handle_query():
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "empty input"}), 400

    try:
        result = generate_sql(text, API_KEY, BASE_URL, MODEL)
        columns, rows = execute_query(result["sql"])
        return jsonify(
            {
                "sql": result["sql"],
                "desc": result["desc"],
                "columns": columns,
                "rows": [list(r) for r in rows],
            }
        )
    except ValueError as e:
        return jsonify({"error": f"Unsafe SQL blocked: {e}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/record", methods=["POST"])
def handle_record():
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "empty input"}), 400

    try:
        parsed = parse_business_text(text, API_KEY, BASE_URL, MODEL)
        record_id = save_record(parsed)
        return jsonify(
            {
                "record_id": record_id,
                "store_name": parsed.get("store_name"),
                "department": parsed.get("department"),
                "date": parsed.get("date"),
                "orders": parsed.get("orders", []),
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5001))
    print(f"Starting server on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)
