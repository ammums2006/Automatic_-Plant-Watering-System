package main

import (
	"database/sql"
	"encoding/csv"
	"fmt"
	"log"
	"math"
	"math/rand"
	"os"
	"time"

	_ "github.com/mattn/go-sqlite3"
)

type SimulatedReading struct {
	Timestamp  time.Time
	Moisture   float64
	PumpActive bool
}

type SimulationConfig struct {
	MinMoisture  float64
	MaxMoisture  float64
	DryThreshold float64
	WetThreshold float64
	Interval     time.Duration
	Duration     time.Duration
	OutputFile   string
	DbPath       string
}

func DefaultConfig() SimulationConfig {
	return SimulationConfig{
		MinMoisture:  10.0,
		MaxMoisture:  90.0,
		DryThreshold: 30.0,
		WetThreshold: 60.0,
		Interval:     2 * time.Second,
		Duration:     5 * time.Minute,
		OutputFile:   "datasets/simulated_data.csv",
		DbPath:       "../plant_watering.db",
	}
}

type MoistureSimulator struct {
	config SimulationConfig
	trend  float64
}

func NewMoistureSimulator(config SimulationConfig) *MoistureSimulator {
	return &MoistureSimulator{
		config: config,
		trend:  rand.Float64()*2 - 1,
	}
}

func (ms *MoistureSimulator) NextReading(pumpActive bool) float64 {
	change := (rand.Float64() - 0.5) * 6
	ms.trend += (rand.Float64() - 0.5) * 0.5
	ms.trend = math.Max(-2, math.Min(2, ms.trend))

	moisture := 50.0 + change + ms.trend*2

	if pumpActive {
		moisture += rand.Float64() * 8
	} else {
		moisture -= rand.Float64() * 3
	}

	if moisture < ms.config.MinMoisture {
		moisture = ms.config.MinMoisture
	}
	if moisture > ms.config.MaxMoisture {
		moisture = ms.config.MaxMoisture
	}

	return math.Round(moisture*10) / 10
}

type DataLogger struct {
	db     *sql.DB
	csvOut *csv.Writer
	file   *os.File
}

func NewDataLogger(dbPath, csvPath string) (*DataLogger, error) {
	db, err := sql.Open("sqlite3", dbPath)
	if err != nil {
		return nil, fmt.Errorf("database open: %w", err)
	}

	file, err := os.Create(csvPath)
	if err != nil {
		return nil, fmt.Errorf("csv create: %w", err)
	}
	csvOut := csv.NewWriter(file)
	csvOut.Write([]string{"Timestamp", "Moisture", "PumpActive"})

	return &DataLogger{db: db, csvOut: csvOut, file: file}, nil
}

func (dl *DataLogger) Log(reading SimulatedReading) {
	_, err := dl.db.Exec(
		"INSERT INTO sensor_logs (moisture, pump_active, recorded_at) VALUES (?, ?, ?)",
		reading.Moisture, boolToInt(reading.PumpActive), reading.Timestamp.Format(time.RFC3339),
	)
	if err != nil {
		log.Printf("DB write error: %v", err)
	}

	dl.csvOut.Write([]string{
		reading.Timestamp.Format(time.RFC3339),
		fmt.Sprintf("%.1f", reading.Moisture),
		fmt.Sprintf("%t", reading.PumpActive),
	})
	dl.csvOut.Flush()
}

func (dl *DataLogger) Close() {
	dl.csvOut.Flush()
	dl.file.Close()
	dl.db.Close()
}

func boolToInt(b bool) int {
	if b {
		return 1
	}
	return 0
}

func runSimulation(config SimulationConfig) {
	fmt.Println("=== Simulation Data Generator ===")
	fmt.Printf("Duration: %v | Interval: %v\n", config.Duration, config.Interval)
	fmt.Printf("Dry Threshold: %.1f%% | Wet Threshold: %.1f%%\n", config.DryThreshold, config.WetThreshold)

	sim := NewMoistureSimulator(config)
	logger, err := NewDataLogger(config.DbPath, config.OutputFile)
	if err != nil {
		log.Fatalf("Logger init failed: %v", err)
	}
	defer logger.Close()

	pumpActive := false
	startTime := time.Now()
	readingCount := 0

	for time.Since(startTime) < config.Duration {
		moisture := sim.NextReading(pumpActive)

		if !pumpActive && moisture < config.DryThreshold {
			pumpActive = true
			fmt.Printf("[PUMP ON]  Moisture: %.1f%% - Dry soil detected\n", moisture)
		} else if pumpActive && moisture >= config.WetThreshold {
			pumpActive = false
			fmt.Printf("[PUMP OFF] Moisture: %.1f%% - Adequate moisture reached\n", moisture)
		}

		reading := SimulatedReading{
			Timestamp:  time.Now(),
			Moisture:   moisture,
			PumpActive: pumpActive,
		}
		logger.Log(reading)
		readingCount++

		status := "IDLE"
		if pumpActive {
			status = "WATERING"
		}
		fmt.Printf("[%s] Moisture: %.1f%% | %s\n", status, moisture, time.Now().Format("15:04:05"))

		time.Sleep(config.Interval)
	}

	fmt.Printf("\n=== Simulation Complete ===\n")
	fmt.Printf("Readings generated: %d\n", readingCount)
	fmt.Printf("Data saved to: %s\n", config.OutputFile)
}

func main() {
	rand.Seed(time.Now().UnixNano())

	config := DefaultConfig()

	if len(os.Args) > 1 {
		duration, err := time.ParseDuration(os.Args[1])
		if err == nil {
			config.Duration = duration
		}
	}

	runSimulation(config)
}
