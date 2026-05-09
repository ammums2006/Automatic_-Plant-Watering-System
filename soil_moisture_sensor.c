#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>

#define MOISTURE_PIN A0
#define ADC_MAX 1023.0
#define DRY_VALUE 720
#define WET_VALUE 310

typedef struct {
    int raw_adc;
    float percentage;
    int timestamp;
} MoistureReading;

int read_adc_value(int pin) {
    return rand() % (DRY_VALUE - WET_VALUE + 1) + WET_VALUE;
}

float convert_to_percentage(int raw_adc) {
    if (raw_adc >= DRY_VALUE) return 0.0;
    if (raw_adc <= WET_VALUE) return 100.0;
    return ((float)(DRY_VALUE - raw_adc) / (DRY_VALUE - WET_VALUE)) * 100.0;
}

MoistureReading read_moisture_sensor() {
    MoistureReading reading;
    reading.raw_adc = read_adc_value(MOISTURE_PIN);
    reading.percentage = convert_to_percentage(reading.raw_adc);
    reading.timestamp = (int)time(NULL);
    return reading;
}

const char* classify_moisture(float percentage) {
    if (percentage < 20) return "DRY";
    if (percentage < 50) return "MODERATE";
    if (percentage < 70) return "MOIST";
    return "WET";
}

int main() {
    srand(time(NULL));
    printf("Soil Moisture Sensor - Data Acquisition\n");
    printf("========================================\n");

    while (1) {
        MoistureReading reading = read_moisture_sensor();
        printf("[%d] ADC:%d | Moisture:%.1f%% | Status:%s\n",
               reading.timestamp, reading.raw_adc,
               reading.percentage, classify_moisture(reading.percentage));
        sleep(2);
    }
    return 0;
}
