const express = require("express");
const sqlite3 = require("sqlite3").verbose();
const path = require("path");
const http = require("http");
const { Server } = require("socket.io");

const app = express();
const server = http.createServer(app);
const io = new Server(server);
const dbPath = path.join(__dirname, "..", "plant_watering.db");

const db = new sqlite3.Database(dbPath, (err) => {
  if (err) console.error("DB Error:", err.message);
  else console.log("Connected to SQLite database");
});

app.use(express.static(path.join(__dirname, "static")));
app.set("view engine", "ejs");
app.set("views", path.join(__dirname, "templates"));

app.get("/", (req, res) => {
  res.render("index");
});

app.get("/api/latest", (req, res) => {
  db.get(
    "SELECT * FROM sensor_logs ORDER BY id DESC LIMIT 1",
    (err, row) => {
      if (err) return res.json({ error: err.message });
      res.json(row || { moisture: 0, pump_active: 0 });
    }
  );
});

app.get("/api/history", (req, res) => {
  const limit = parseInt(req.query.limit) || 50;
  db.all(
    "SELECT * FROM sensor_logs ORDER BY id DESC LIMIT ?",
    [limit],
    (err, rows) => {
      if (err) return res.json({ error: err.message });
      res.json(rows.reverse());
    }
  );
});

app.get("/api/stats", (req, res) => {
  db.get(
    `SELECT
      COUNT(*) as total_readings,
      ROUND(AVG(moisture), 1) as avg_moisture,
      SUM(pump_active) as pump_on_count,
      MIN(moisture) as min_moisture,
      MAX(moisture) as max_moisture,
      ROUND(AVG(CASE WHEN pump_active=1 THEN 1 ELSE 0 END) * 100, 1) as pump_usage_pct
    FROM sensor_logs`,
    (err, row) => {
      if (err) return res.json({ error: err.message });
      res.json(row);
    }
  );
});

app.get("/api/events", (req, res) => {
  db.all(
    "SELECT * FROM pump_activity ORDER BY id DESC LIMIT 20",
    (err, rows) => {
      if (err) return res.json({ error: err.message });
      res.json(rows);
    }
  );
});

io.on("connection", (socket) => {
  console.log("Dashboard client connected");

  const interval = setInterval(() => {
    db.get(
      "SELECT * FROM sensor_logs ORDER BY id DESC LIMIT 1",
      (err, row) => {
        if (!err && row) {
          socket.emit("sensor_update", row);
        }
      }
    );
  }, 2000);

  socket.on("disconnect", () => {
    clearInterval(interval);
    console.log("Dashboard client disconnected");
  });
});

const PORT = process.env.PORT || 5000;
server.listen(PORT, "0.0.0.0", () => {
  console.log(`Dashboard running at http://127.0.0.1:${PORT}`);
});
