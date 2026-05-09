const socket = io();
const moistureCtx = document.getElementById("moistureChart").getContext("2d");
const pumpCtx = document.getElementById("pumpChart").getContext("2d");
const labels = [];
const moistureData = [];
const pumpData = [];
const MAX_POINTS = 50;

const moistureChart = new Chart(moistureCtx, {
  type: "line",
  data: {
    labels,
    datasets: [
      {
        label: "Soil Moisture (%)",
        data: moistureData,
        borderColor: "#4caf50",
        backgroundColor: "rgba(76, 175, 80, 0.1)",
        fill: true,
        tension: 0.3,
        pointRadius: 3,
      },
      {
        label: "Dry Threshold (30%)",
        data: [],
        borderColor: "#f44336",
        borderDash: [5, 5],
        pointRadius: 0,
      },
      {
        label: "Wet Threshold (60%)",
        data: [],
        borderColor: "#2196f3",
        borderDash: [5, 5],
        pointRadius: 0,
      },
    ],
  },
  options: {
    responsive: true,
    scales: {
      y: { min: 0, max: 100, title: { display: true, text: "Moisture (%)" } },
      x: { title: { display: true, text: "Time" } },
    },
    plugins: {
      annotation: {
        annotations: {
          dryLine: { type: "line", yMin: 30, yMax: 30, borderColor: "#f44336", borderWidth: 2, borderDash: [5, 5] },
          wetLine: { type: "line", yMin: 60, yMax: 60, borderColor: "#2196f3", borderWidth: 2, borderDash: [5, 5] },
        },
      },
    },
  },
});

const pumpChart = new Chart(pumpCtx, {
  type: "bar",
  data: {
    labels,
    datasets: [
      {
        label: "Pump Active",
        data: pumpData,
        backgroundColor: (ctx) => (ctx.raw > 0 ? "#f44336" : "rgba(255,255,255,0.1)"),
        borderRadius: 4,
      },
    ],
  },
  options: {
    responsive: true,
    scales: {
      y: { min: 0, max: 1, title: { display: true, text: "Pump State" }, ticks: { callback: (v) => (v ? "ON" : "OFF") } },
      x: { title: { display: true, text: "Time" } },
    },
  },
});

const dryThresholdLine = [];
const wetThresholdLine = [];
for (let i = 0; i < MAX_POINTS; i++) {
  dryThresholdLine.push(30);
  wetThresholdLine.push(60);
}
moistureChart.data.datasets[1].data = dryThresholdLine;
moistureChart.data.datasets[2].data = wetThresholdLine;

async function fetchHistory() {
  try {
    const res = await fetch("/api/history?limit=50");
    const data = await res.json();
    data.forEach((row) => {
      const time = new Date(row.recorded_at).toLocaleTimeString();
      labels.push(time);
      moistureData.push(row.moisture);
      pumpData.push(row.pump_active);
    });
    moistureChart.update();
    pumpChart.update();
  } catch (e) {
    console.error("History fetch error:", e);
  }
}

async function fetchStats() {
  try {
    const res = await fetch("/api/stats");
    const stats = await res.json();
    document.getElementById("totalReadings").textContent = stats.total_readings || 0;
    document.getElementById("avgMoisture").textContent = (stats.avg_moisture || 0) + "%";
    document.getElementById("pumpUsage").textContent = (stats.pump_usage_pct || 0) + "%";
  } catch (e) {
    console.error("Stats fetch error:", e);
  }
}

async function fetchEvents() {
  try {
    const res = await fetch("/api/events");
    const events = await res.json();
    const tbody = document.getElementById("eventsBody");
    tbody.innerHTML = events
      .map(
        (e) =>
          `<tr><td>${new Date(e.recorded_at).toLocaleString()}</td><td>${e.event}</td><td>${e.details || ""}</td></tr>`
      )
      .join("");
  } catch (e) {
    console.error("Events fetch error:", e);
  }
}

socket.on("sensor_update", (data) => {
  const time = new Date(data.recorded_at).toLocaleTimeString();
  const moisture = data.moisture;
  const pumpActive = data.pump_active;

  document.getElementById("currentMoisture").textContent = moisture + "%";
  document.getElementById("moistureBar").style.width = moisture + "%";

  const pumpEl = document.getElementById("pumpStatus");
  const pumpText = document.getElementById("pumpStatusText");
  if (pumpActive) {
    pumpEl.textContent = "ON";
    pumpEl.style.color = "#f44336";
    pumpText.textContent = "Watering...";
  } else {
    pumpEl.textContent = "OFF";
    pumpEl.style.color = "#4caf50";
    pumpText.textContent = "Idle";
  }

  if (moisture < 20) {
    document.getElementById("currentMoisture").style.color = "#f44336";
  } else if (moisture > 60) {
    document.getElementById("currentMoisture").style.color = "#2196f3";
  } else {
    document.getElementById("currentMoisture").style.color = "#4caf50";
  }

  labels.push(time);
  moistureData.push(moisture);
  pumpData.push(pumpActive);

  if (labels.length > MAX_POINTS) {
    labels.shift();
    moistureData.shift();
    pumpData.shift();
  }

  moistureChart.update();
  pumpChart.update();
  fetchEvents();
  fetchStats();
});

fetchHistory();
fetchStats();
fetchEvents();

setInterval(fetchStats, 5000);
setInterval(fetchEvents, 5000);
