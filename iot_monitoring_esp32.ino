#include <WiFi.h>
#include <WiFiClient.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

const char* WIFI_SSID = "YourWiFiSSID";
const char* WIFI_PASS = "YourWiFiPassword";
const char* SERVER_URL = "http://your-server-ip:5000/api/sensor";

const int MOISTURE_PIN = 34;
const int PUMP_PIN = 26;
const int LED_PIN = 2;

const int DRY_VALUE = 2800;
const int WET_VALUE = 1200;
const float DRY_THRESHOLD = 30.0;
const float WET_THRESHOLD = 60.0;

bool pumpActive = false;
unsigned long lastReadingTime = 0;
const unsigned long READING_INTERVAL = 5000;

void connectToWiFi() {
  Serial.print("Connecting to WiFi");
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected!");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
}

float readMoisture() {
  int rawValue = analogRead(MOISTURE_PIN);
  float moisture = map(rawValue, DRY_VALUE, WET_VALUE, 0, 100);
  moisture = constrain(moisture, 0.0, 100.0);
  return moisture;
}

void controlPump(bool state) {
  pumpActive = state;
  digitalWrite(PUMP_PIN, state ? HIGH : LOW);
  digitalWrite(LED_PIN, state ? HIGH : LOW);
  Serial.printf("Pump %s\n", state ? "ON" : "OFF");
}

void sendToServer(float moisture, bool pumpState) {
  if (WiFi.status() != WL_CONNECTED) return;

  HTTPClient http;
  http.begin(SERVER_URL);
  http.addHeader("Content-Type", "application/json");

  StaticJsonDocument<200> doc;
  doc["moisture"] = moisture;
  doc["pump_active"] = pumpState ? 1 : 0;
  doc["recorded_at"] = "";

  String payload;
  serializeJson(doc, payload);

  int httpCode = http.POST(payload);
  if (httpCode > 0) {
    Serial.printf("Server response: %d\n", httpCode);
  } else {
    Serial.printf("Server error: %s\n", http.errorToString(httpCode).c_str());
  }
  http.end();
}

void setup() {
  Serial.begin(115200);

  pinMode(MOISTURE_PIN, INPUT);
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);

  digitalWrite(PUMP_PIN, LOW);
  digitalWrite(LED_PIN, LOW);

  connectToWiFi();
  Serial.println("ESP32 IoT Monitoring Started");
}

void loop() {
  if (millis() - lastReadingTime >= READING_INTERVAL) {
    lastReadingTime = millis();

    float moisture = readMoisture();
    Serial.printf("Moisture: %.1f%%\n", moisture);

    if (!pumpActive && moisture < DRY_THRESHOLD) {
      controlPump(true);
    } else if (pumpActive && moisture >= WET_THRESHOLD) {
      controlPump(false);
    }

    sendToServer(moisture, pumpActive);

    if (moisture < 20) {
      Serial.println("ALERT: Critical dry soil!");
    } else if (moisture > 80) {
      Serial.println("ALERT: Overwatered!");
    }
  }
}
