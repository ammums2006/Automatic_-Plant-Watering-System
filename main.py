import sys
import os
import threading
import time
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)


def run_watering_system():
    from automatic_watering_system import AutomaticWateringSystem
    system = AutomaticWateringSystem(config_path="config.yaml")
    system.start()


def run_dashboard():
    dashboard_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dashboard")
    sys.path.insert(0, dashboard_dir)
    os.chdir(dashboard_dir)
    if sys.platform == "win32":
        os.system("start http://127.0.0.1:5000")
    try:
        from server_dashboard import app
        app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
    except ImportError:
        log.info("To run the dashboard: cd dashboard && npm install && npm start")


def run_simulation():
    log.info("Starting simulation mode...")

    import random
    import sqlite3
    from datetime import datetime

    conn = sqlite3.connect("plant_watering.db")
    with open("src/database.sql") as f:
        conn.executescript(f.read())

    dry_threshold = 30
    wet_threshold = 60
    pump_active = False
    trend = 50.0
    readings = 0

    log.info("Simulation running for 60 seconds...")
    try:
        for _ in range(30):
            change = (random.random() - 0.5) * 8
            trend += change
            trend = max(10, min(90, trend))

            if pump_active:
                trend += random.random() * 5
            else:
                trend -= random.random() * 2

            moisture = round(max(10, min(90, trend)), 1)

            if not pump_active and moisture < dry_threshold:
                pump_active = True
                log.info(f"[PUMP ON] Moisture: {moisture}% - Dry soil detected")
                conn.execute(
                    "INSERT INTO pump_activity (event, details, recorded_at) VALUES (?, ?, ?)",
                    ("PUMP_ON", f"Moisture dropped to {moisture}%", datetime.now().isoformat()),
                )
            elif pump_active and moisture >= wet_threshold:
                pump_active = False
                log.info(f"[PUMP OFF] Moisture: {moisture}% - Adequate moisture")
                conn.execute(
                    "INSERT INTO pump_activity (event, details, recorded_at) VALUES (?, ?, ?)",
                    ("PUMP_OFF", f"Moisture reached {moisture}%", datetime.now().isoformat()),
                )

            conn.execute(
                "INSERT INTO sensor_logs (moisture, pump_active, recorded_at) VALUES (?, ?, ?)",
                (moisture, int(pump_active), datetime.now().isoformat()),
            )
            conn.commit()
            readings += 1

            status = "WATERING" if pump_active else "IDLE"
            log.info(f"[{status}] Moisture: {moisture}%")
            time.sleep(2)

    except KeyboardInterrupt:
        pass

    log.info(f"Simulation complete. {readings} readings logged.")
    conn.close()


def init_database():
    import sqlite3
    conn = sqlite3.connect("plant_watering.db")
    with open("src/database.sql") as f:
        conn.executescript(f.read())
    conn.close()
    log.info("Database initialized")


def print_usage():
    print("Usage: python main.py [mode]")
    print("Modes:")
    print("  system      - Run automatic watering system")
    print("  dashboard   - Start web dashboard server")
    print("  simulation  - Run simulation mode (no hardware)")
    print("  initdb      - Initialize database only")
    print("  all         - Run simulation + dashboard together")


if __name__ == "__main__":
    init_database()

    mode = sys.argv[1] if len(sys.argv) > 1 else "simulation"

    if mode == "system":
        run_watering_system()
    elif mode == "dashboard":
        run_dashboard()
    elif mode == "simulation":
        run_simulation()
    elif mode == "initdb":
        pass
    elif mode == "all":
        sim_thread = threading.Thread(target=run_simulation, daemon=True)
        sim_thread.start()
        time.sleep(2)
        run_dashboard()
    else:
        print_usage()
