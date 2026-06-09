"""
app.py — Flask backend for AI Time Matrix.

Serves the single-page app and provides RESTful JSON API for events.
"""

import json
import os
import sys
from datetime import datetime, timezone
import json
from flask import Flask, request, jsonify, send_from_directory

# Add parent dir so event_store can be found regardless of CWD
sys.path.insert(0, os.path.dirname(__file__))
from event_store import get_all, get_by_id, create, update, delete, batch_create, query

app = Flask(__name__, static_folder="static", static_url_path="")
app.config['JSON_AS_ASCII'] = False

# Force UTF-8 JSON body parsing (bypasses Flask charset detection issues)
def _parse_json_body():
    raw = request.get_data()
    if not raw:
        return None
    try:
        return json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return request.get_json(force=True, silent=True)

# ── CORS (allow mobile/any origin) ──────────────────────────────────────
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Content-Type; charset=utf-8"
    return response


# ── Static pages ─────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Main page: full-screen four-quadrant timeline."""
    return send_from_directory("static", "matrix.html")


@app.route("/batch")
def batch():
    """Batch import page (the old index.html)."""
    return send_from_directory("static", "index.html")


@app.route("/matrix")
def matrix():
    return send_from_directory("static", "matrix.html")


@app.route("/calendar")
def calendar():
    return send_from_directory("static", "calendar.html")


# ── Events API ──────────────────────────────────────────────────────────

@app.route("/api/events", methods=["GET"])
def api_get_events():
    """List events. Optional query params: quadrant, status."""
    quadrant = request.args.get("quadrant")
    status = request.args.get("status")
    if quadrant or status:
        events = query(quadrant=quadrant, status=status)
    else:
        events = get_all()
    return jsonify(events)


@app.route("/api/events", methods=["POST"])
def api_create_event():
    data = _parse_json_body()
    if not data or not data.get("title") or not data.get("deadline"):
        return jsonify({"error": "title and deadline are required"}), 400
    event = create(
        title=data["title"],
        deadline=data["deadline"],
        importance=data.get("importance", 5),
        description=data.get("description", ""),
        source=data.get("source", "form"),
    )
    return jsonify(event), 201


@app.route("/api/events/<event_id>", methods=["GET"])
def api_get_event(event_id):
    event = get_by_id(event_id)
    if not event:
        return jsonify({"error": "not found"}), 404
    return jsonify(event)


@app.route("/api/events/<event_id>", methods=["PUT"])
def api_update_event(event_id):
    data = _parse_json_body()
    event = update(event_id, data)
    if not event:
        return jsonify({"error": "not found"}), 404
    return jsonify(event)


@app.route("/api/events/<event_id>", methods=["DELETE"])
def api_delete_event(event_id):
    ok = delete(event_id)
    if not ok:
        return jsonify({"error": "not found"}), 404
    return jsonify({"ok": True})


@app.route("/api/events/batch", methods=["POST"])
def api_batch_events():
    data = _parse_json_body()
    if data is None:
        return jsonify({"error": "invalid JSON"}), 400
    entries = data if isinstance(data, list) else data.get("events", [])
    if not entries:
        return jsonify({"error": "events list required"}), 400
    results = batch_create(entries)
    return jsonify(results), 201


@app.route("/api/now", methods=["GET"])
def api_now():
    """Return server's current time in ISO format (for sync)."""
    return jsonify({"now": datetime.now(timezone.utc).isoformat(timespec="seconds")})


# ── Entry ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 8080))
    debug = os.environ.get("DEBUG", "").lower() in ("1", "true", "yes")
    print(f"** AI Time Matrix running at http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
