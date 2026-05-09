CREATE TABLE IF NOT EXISTS sensor_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    moisture REAL NOT NULL,
    temperature REAL,
    humidity REAL,
    pump_active INTEGER DEFAULT 0,
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pump_activity (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event TEXT NOT NULL,
    details TEXT,
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS plant_health (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    moisture REAL,
    health_score REAL,
    condition TEXT,
    analyzed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS irrigation_efficiency (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    total_waterings INTEGER DEFAULT 0,
    total_pump_time_sec REAL DEFAULT 0,
    avg_moisture REAL,
    water_saved_liters REAL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_sensor_time ON sensor_logs(recorded_at);
CREATE INDEX IF NOT EXISTS idx_pump_event ON pump_activity(event);
CREATE INDEX IF NOT EXISTS idx_health_time ON plant_health(analyzed_at);

CREATE VIEW IF NOT EXISTS v_daily_summary AS
SELECT
    DATE(recorded_at) as date,
    COUNT(*) as readings,
    ROUND(AVG(moisture), 1) as avg_moisture,
    SUM(pump_active) as pump_activations,
    ROUND(AVG(CASE WHEN pump_active=1 THEN 1 ELSE 0 END) * 100, 1) as uptime_pct
FROM sensor_logs
GROUP BY DATE(recorded_at)
ORDER BY date DESC;
