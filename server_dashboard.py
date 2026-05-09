import os
import sqlite3
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO
from flask_cors import CORS

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plant_watering.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/latest")
def api_latest():
    conn = get_db()
    row = conn.execute("SELECT * FROM sensor_logs ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return jsonify(dict(row) if row else {"moisture": 0, "pump_active": 0})


@app.route("/api/history")
def api_history():
    limit = request.args.get("limit", 50, type=int)
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM sensor_logs ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in reversed(rows)])


@app.route("/api/stats")
def api_stats():
    conn = get_db()
    row = conn.execute("""
        SELECT
            COUNT(*) as total_readings,
            ROUND(AVG(moisture), 1) as avg_moisture,
            SUM(pump_active) as pump_on_count,
            MIN(moisture) as min_moisture,
            MAX(moisture) as max_moisture,
            ROUND(AVG(CASE WHEN pump_active=1 THEN 1 ELSE 0 END) * 100, 1) as pump_usage_pct
        FROM sensor_logs
    """).fetchone()
    conn.close()
    return jsonify(dict(row) if row else {})


@app.route("/api/events")
def api_events():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM pump_activity ORDER BY id DESC LIMIT 20"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


def emit_latest():
    conn = get_db()
    row = conn.execute("SELECT * FROM sensor_logs ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    if row:
        socketio.emit("sensor_update", dict(row))


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=False, allow_unsafe_werkzeug=True)
