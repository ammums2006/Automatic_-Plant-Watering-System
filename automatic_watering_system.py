import time
import logging
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Optional

import yaml

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler("logs/system.log"), logging.StreamHandler()],
)
log = logging.getLogger(__name__)


@dataclass
class SensorReading:
    moisture: float
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    timestamp: str = ""


class MoistureSensor:
    def __init__(self, config: dict):
        self.config = config
        self.min_moisture = config["sensor"]["simulate_min_moisture"]
        self.max_moisture = config["sensor"]["simulate_max_moisture"]
        self._sim_mode = config["system"]["mode"] == "simulation"

    def read(self) -> SensorReading:
        import random

        if self._sim_mode:
            moisture = random.uniform(self.min_moisture, self.max_moisture)
        else:
            moisture = self._read_hardware()

        return SensorReading(
            moisture=round(moisture, 1),
            timestamp=datetime.now().isoformat(),
        )

    def _read_hardware(self) -> float:
        import serial

        try:
            ser = serial.Serial("COM3", 9600, timeout=2)
            raw = ser.readline().decode().strip()
            adc = int(raw)
            dry = 720
            wet = 310
            if adc >= dry:
                return 0.0
            if adc <= wet:
                return 100.0
            return ((dry - adc) / (dry - wet)) * 100.0
        except Exception as e:
            log.error(f"Hardware read failed: {e}")
            return 50.0


class PumpController:
    def __init__(self, config: dict):
        self.dry_threshold = config["thresholds"]["dry_threshold"]
        self.wet_threshold = config["thresholds"]["wet_threshold"]
        self.critical_dry = config["thresholds"]["critical_dry"]
        self.active = False

    def evaluate(self, moisture: float) -> Optional[str]:
        if self.active and moisture >= self.wet_threshold:
            self.active = False
            return "PUMP_OFF"
        if not self.active and moisture < self.dry_threshold:
            self.active = True
            return "PUMP_ON"
        if moisture < self.critical_dry:
            return "CRITICAL_DRY"
        return None


class DatabaseManager:
    def __init__(self, db_url: str):
        db_path = db_url.replace("sqlite:///", "")
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_tables()

    def _init_tables(self):
        with open("src/database.sql") as f:
            self.conn.executescript(f.read())

    def log_sensor(self, reading: SensorReading, pump_state: bool):
        self.conn.execute(
            "INSERT INTO sensor_logs (moisture, pump_active, recorded_at) VALUES (?, ?, ?)",
            (reading.moisture, int(pump_state), reading.timestamp),
        )
        self.conn.commit()

    def log_event(self, event: str, details: str = ""):
        self.conn.execute(
            "INSERT INTO pump_activity (event, details, recorded_at) VALUES (?, ?, ?)",
            (event, details, datetime.now().isoformat()),
        )
        self.conn.commit()

    def get_recent(self, limit: int = 50):
        cur = self.conn.execute(
            "SELECT * FROM sensor_logs ORDER BY id DESC LIMIT ?", (limit,)
        )
        return cur.fetchall()

    def get_stats(self):
        cur = self.conn.execute("""
            SELECT
                COUNT(*) as total_readings,
                ROUND(AVG(moisture), 1) as avg_moisture,
                SUM(pump_active) as pump_on_count,
                ROUND(AVG(CASE WHEN pump_active=1 THEN 1 ELSE 0 END) * 100, 1) as pump_usage_pct
            FROM sensor_logs
        """)
        return dict(zip([d[0] for d in cur.description], cur.fetchone()))


class AlertManager:
    def __init__(self, config: dict):
        self.config = config

    def send_alert(self, message: str):
        log.warning(f"ALERT: {message}")
        if self.config["alerts"]["email_enabled"]:
            self._send_email(message)

    def _send_email(self, message: str):
        log.info(f"Email alert would be sent: {message}")


class AutomaticWateringSystem:
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path) as f:
            self.config = yaml.safe_load(f)

        self.sensor = MoistureSensor(self.config)
        self.pump = PumpController(self.config)
        self.db = DatabaseManager(self.config["system"]["database"])
        self.alerts = AlertManager(self.config)
        self.interval = self.config["sensor"]["reading_interval_sec"]
        self.running = False

    def start(self):
        self.running = True
        log.info("Automatic Plant Watering System started")
        self.db.log_event("SYSTEM_START", "System initialized in %s mode" % self.config["system"]["mode"])

        while self.running:
            try:
                reading = self.sensor.read()
                action = self.pump.evaluate(reading.moisture)

                if action == "CRITICAL_DRY":
                    self.alerts.send_alert(
                        f"Critical dry soil detected! Moisture: {reading.moisture}%"
                    )

                if action in ("PUMP_ON", "PUMP_OFF"):
                    self.db.log_event(action, f"Moisture was {reading.moisture}%")

                self.db.log_sensor(reading, self.pump.active)

                log.info(
                    "Moisture: %.1f%% | Pump: %s | Action: %s",
                    reading.moisture,
                    "ON" if self.pump.active else "OFF",
                    action or "NONE",
                )

                time.sleep(self.interval)

            except KeyboardInterrupt:
                self.stop()
            except Exception as e:
                log.error(f"System error: {e}")
                time.sleep(1)

    def stop(self):
        self.running = False
        self.db.log_event("SYSTEM_STOP", "System stopped")
        self.conn.close()
        log.info("System stopped")


if __name__ == "__main__":
    system = AutomaticWateringSystem()
    system.start()
