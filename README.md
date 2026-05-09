# Automatic Plant Watering System

Smart IoT-based irrigation system that monitors soil moisture and automatically waters plants when needed. Supports both hardware (Arduino/ESP32) and simulation modes.

## Project Structure

```
Automatic-Plant-Watering-System/
├── src/
│   ├── main.py                        # Entry point (simulation, dashboard, all modes)
│   ├── automatic_watering_system.py   # Core automation logic
│   ├── soil_moisture_sensor.c         # Sensor data acquisition (C)
│   ├── watering_controller.cpp        # Irrigation control logic (C++)
│   ├── plant_health_monitor.java      # Plant health analysis (Java)
│   └── database.sql                   # SQLite schema
├── simulation/
│   └── simulation_data_generator.go   # Virtual moisture data (Go)
├── hardware/
│   └── iot_monitoring_esp32.ino       # ESP32 IoT firmware
├── dashboard/
│   ├── server_dashboard.js            # Express + Socket.IO server
│   ├── templates/index.html           # Dashboard UI
│   └── static/
│       ├── style.css                  # Dashboard styling
│       └── dashboard.js               # Real-time charts
├── models/                            # ML models (future)
├── datasets/                          # Generated simulation data
├── logs/                              # System logs
├── docs/
│   ├── wiring_guide.md                # Hardware setup
│   └── report.md                      # Technical report
├── config.yaml                        # Threshold & system config
├── requirements.txt                   # Python dependencies
└── README.md
```

## Quick Start (Simulation Mode - No Hardware)

```bash
# 1. Clone and enter project
cd Automatic-Plant-Watering-System

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate      # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run simulation (generates data, logs to DB)
python src/main.py simulation

# 5. (Optional - needs Node.js) Start dashboard
# cd dashboard && npm install && npm start
# Open http://127.0.0.1:5000
```

## Modes

| Command | Description |
|---------|-------------|
| `python src/main.py simulation` | Run simulation with virtual sensor data |
| `python src/main.py system` | Run with real hardware (Arduino) |
| `python src/main.py dashboard` | Start web dashboard only |
| `python src/main.py initdb` | Initialize SQLite database |
| `python src/main.py all` | Run simulation + dashboard together |

## Hardware Setup

See `docs/wiring_guide.md` for full wiring instructions.

**Components:** Arduino UNO, Soil Moisture Sensor, 5V Relay, Mini Water Pump

## Configuration

Edit `config.yaml` to adjust:
- `mode`: `simulation` or `hardware`
- `thresholds.dry_threshold`: Pump ON when moisture below this (default: 30%)
- `thresholds.wet_threshold`: Pump OFF when moisture above this (default: 60%)
- `sensor.reading_interval_sec`: How often to read sensor

## Voice Commands (Dashboard)

The web dashboard supports browser-based voice control using the Web Speech API. Click the microphone button and say commands like "Water the plants" or "Check moisture".

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Hardware | Arduino UNO, ESP32, Soil Moisture Sensor, Relay, Pump |
| Firmware | Embedded C/C++ (Arduino IDE) |
| Backend | Python (Flask), Node.js (Express + Socket.IO) |
| Frontend | HTML5, CSS3, JavaScript (Chart.js) |
| Database | SQLite |
| Simulation | Go, Python |
| Analysis | Java |
| IoT | ESP32, WiFi, HTTP/JSON |
