import java.io.*;
import java.sql.*;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;

class PlantHealthRecord {
    double moisture;
    double healthScore;
    String condition;
    LocalDateTime timestamp;

    public PlantHealthRecord(double moisture, double healthScore, String condition, LocalDateTime timestamp) {
        this.moisture = moisture;
        this.healthScore = healthScore;
        this.condition = condition;
        this.timestamp = timestamp;
    }

    @Override
    public String toString() {
        return String.format("[%s] Moisture: %.1f%% | Health: %.1f%% | Condition: %s",
                timestamp.format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")),
                moisture, healthScore, condition);
    }
}

class DatabaseConnector {
    private static final String DB_URL = "jdbc:sqlite:plant_watering.db";

    public static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(DB_URL);
    }

    public static List<SensorLog> getRecentReadings(int limit) {
        List<SensorLog> logs = new ArrayList<>();
        String sql = "SELECT moisture, pump_active, recorded_at FROM sensor_logs ORDER BY id DESC LIMIT ?";

        try (Connection conn = getConnection();
             PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setInt(1, limit);
            ResultSet rs = stmt.executeQuery();
            while (rs.next()) {
                logs.add(new SensorLog(
                        rs.getDouble("moisture"),
                        rs.getInt("pump_active") == 1,
                        rs.getString("recorded_at")
                ));
            }
        } catch (SQLException e) {
            System.err.println("DB read error: " + e.getMessage());
        }
        return logs;
    }

    public static void saveHealthRecord(PlantHealthRecord record) {
        String sql = "INSERT INTO plant_health (moisture, health_score, condition, analyzed_at) VALUES (?, ?, ?, ?)";

        try (Connection conn = getConnection();
             PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setDouble(1, record.moisture);
            stmt.setDouble(2, record.healthScore);
            stmt.setString(3, record.condition);
            stmt.setString(4, record.timestamp.toString());
            stmt.executeUpdate();
        } catch (SQLException e) {
            System.err.println("DB write error: " + e.getMessage());
        }
    }
}

class SensorLog {
    double moisture;
    boolean pumpActive;
    String recordedAt;

    public SensorLog(double moisture, boolean pumpActive, String recordedAt) {
        this.moisture = moisture;
        this.pumpActive = pumpActive;
        this.recordedAt = recordedAt;
    }
}

class PlantHealthAnalyzer {
    private static final double OPTIMAL_MIN = 40.0;
    private static final double OPTIMAL_MAX = 70.0;
    private static final double STRESS_DRY = 25.0;
    private static final double STRESS_WET = 80.0;

    public PlantHealthRecord analyze(double moisture) {
        double healthScore;
        String condition;

        if (moisture >= OPTIMAL_MIN && moisture <= OPTIMAL_MAX) {
            healthScore = 90.0 + (moisture - OPTIMAL_MIN) / (OPTIMAL_MAX - OPTIMAL_MIN) * 10.0;
            condition = "HEALTHY";
        } else if (moisture >= STRESS_DRY && moisture < OPTIMAL_MIN) {
            healthScore = 50.0 + ((moisture - STRESS_DRY) / (OPTIMAL_MIN - STRESS_DRY)) * 40.0;
            condition = "SLIGHTLY_DRY";
        } else if (moisture > OPTIMAL_MAX && moisture <= STRESS_WET) {
            healthScore = 50.0 + ((STRESS_WET - moisture) / (STRESS_WET - OPTIMAL_MAX)) * 40.0;
            condition = "SLIGHTLY_WET";
        } else if (moisture < STRESS_DRY) {
            healthScore = Math.max(0, 10.0 + (moisture / STRESS_DRY) * 40.0);
            condition = "STRESSED_DRY";
        } else {
            healthScore = Math.max(0, 10.0 + ((100.0 - moisture) / (100.0 - STRESS_WET)) * 40.0);
            condition = "STRESSED_WET";
        }

        healthScore = Math.min(100, Math.max(0, healthScore));
        return new PlantHealthRecord(moisture, Math.round(healthScore * 10.0) / 10.0, condition, LocalDateTime.now());
    }

    public String getRecommendation(PlantHealthRecord record) {
        switch (record.condition) {
            case "HEALTHY":
                return "Plant is healthy. Maintain current watering schedule.";
            case "SLIGHTLY_DRY":
                return "Soil slightly dry. Consider increasing watering frequency.";
            case "SLIGHTLY_WET":
                return "Soil slightly wet. Reduce watering slightly.";
            case "STRESSED_DRY":
                return "CRITICAL: Plant is severely dry. Water immediately!";
            case "STRESSED_WET":
                return "WARNING: Overwatered! Stop watering and improve drainage.";
            default:
                return "Unknown condition. Check sensor.";
        }
    }
}

public class plant_health_monitor {

    public static void main(String[] args) {
        System.out.println("=== Plant Health Monitor ===");
        System.out.println("Analyzing soil moisture and plant health...\n");

        PlantHealthAnalyzer analyzer = new PlantHealthAnalyzer();
        List<SensorLog> recentLogs = DatabaseConnector.getRecentReadings(10);

        if (recentLogs.isEmpty()) {
            System.out.println("No sensor data found. Running with default simulation...\n");
            double[] simulatedMoisture = {15.0, 28.0, 45.0, 55.0, 72.0, 85.0, 35.0, 50.0, 65.0, 20.0};
            for (double moisture : simulatedMoisture) {
                PlantHealthRecord record = analyzer.analyze(moisture);
                System.out.println(record);
                System.out.println("  -> " + analyzer.getRecommendation(record));
                DatabaseConnector.saveHealthRecord(record);
            }
        } else {
            for (SensorLog log : recentLogs) {
                PlantHealthRecord record = analyzer.analyze(log.moisture);
                System.out.println(record);
                System.out.println("  -> " + analyzer.getRecommendation(record));
                DatabaseConnector.saveHealthRecord(record);
            }
        }

        System.out.println("\n=== Health Analysis Complete ===");
    }
}
