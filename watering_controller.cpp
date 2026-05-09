#include <iostream>
#include <fstream>
#include <string>
#include <chrono>
#include <thread>
#include <ctime>
#include <iomanip>
#include <sstream>

using namespace std;

class WateringController {
private:
    float dryThreshold;
    float wetThreshold;
    int pumpPin;
    bool pumpActive;
    time_t lastWateringTime;
    int wateringCycleCount;

public:
    WateringController(float dry, float wet, int pin)
        : dryThreshold(dry), wetThreshold(wet), pumpPin(pin),
          pumpActive(false), lastWateringTime(0), wateringCycleCount(0) {}

    string getCurrentTimestamp() {
        auto now = chrono::system_clock::now();
        auto in_time_t = chrono::system_clock::to_time_t(now);
        stringstream ss;
        ss << put_time(localtime(&in_time_t), "%Y-%m-%d %H:%M:%S");
        return ss.str();
    }

    bool shouldStartPump(float moisture) {
        return moisture < dryThreshold && !pumpActive;
    }

    bool shouldStopPump(float moisture) {
        return moisture >= wetThreshold && pumpActive;
    }

    void activatePump() {
        pumpActive = true;
        lastWateringTime = time(nullptr);
        wateringCycleCount++;
        logActivity("PUMP_ON", "Pump activated - soil moisture below threshold");
        cout << "[PUMP] ON - Watering started at " << getCurrentTimestamp() << endl;
    }

    void deactivatePump() {
        pumpActive = false;
        logActivity("PUMP_OFF", "Pump deactivated - adequate moisture level reached");
        cout << "[PUMP] OFF - Watering stopped at " << getCurrentTimestamp() << endl;
    }

    void logActivity(const string& event, const string& description) {
        ofstream logfile("logs/watering_log.txt", ios::app);
        if (logfile.is_open()) {
            logfile << "[" << getCurrentTimestamp() << "] "
                    << event << " - " << description << endl;
            logfile.close();
        }
    }

    void evaluate(float moisture) {
        if (shouldStartPump(moisture)) {
            activatePump();
        } else if (shouldStopPump(moisture)) {
            deactivatePump();
        }
    }

    bool isPumpActive() const { return pumpActive; }
    int getCycleCount() const { return wateringCycleCount; }
};

int main() {
    cout << "Automatic Watering Controller v1.0" << endl;
    cout << "===================================" << endl;

    WateringController controller(30.0, 60.0, 7);

    float simulatedMoisture[] = {25, 22, 18, 15, 35, 50, 65, 70, 55, 40};
    int numReadings = sizeof(simulatedMoisture) / sizeof(simulatedMoisture[0]);

    for (int i = 0; i < numReadings; i++) {
        cout << "\nMoisture: " << simulatedMoisture[i] << "%" << endl;
        controller.evaluate(simulatedMoisture[i]);
        cout << "Pump State: " << (controller.isPumpActive() ? "RUNNING" : "OFF") << endl;
        cout << "Total Cycles: " << controller.getCycleCount() << endl;
        this_thread::sleep_for(chrono::seconds(1));
    }

    return 0;
}
