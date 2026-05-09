# Hardware Wiring Guide - Automatic Plant Watering System

## Components Required

| Component              | Quantity | Purpose                          |
|------------------------|----------|----------------------------------|
| Arduino UNO            | 1        | Main microcontroller             |
| Soil Moisture Sensor   | 1        | Measure soil moisture            |
| 5V Relay Module        | 1        | Switch pump on/off               |
| Mini Water Pump        | 1        | Water delivery                   |
| 16x2 LCD Display (opt) | 1        | Display moisture & pump status   |
| Breadboard             | 1        | Prototyping                      |
| Jumper Wires           | 20       | Connections                      |
| 5V Power Supply        | 1        | Power for Arduino and pump       |
| USB Cable              | 1        | Programming Arduino              |

## Pin Connections (Arduino UNO)

### Soil Moisture Sensor
```
Sensor Pin      Arduino Pin
-----------    ------------
VCC             5V
GND             GND
A0 (Analog)     A0
```

### Relay Module
```
Relay Pin       Arduino Pin
----------     ------------
IN (Signal)    D7
VCC            5V
GND            GND
```

### Mini Water Pump
```
Pump Wire       Relay Connection
---------      -----------------
Positive (+)   NO (Normally Open)
Negative (-)   COM (Common)
```

### LCD Display (Optional - I2C)
```
LCD Pin         Arduino Pin
--------       ------------
VCC            5V
GND            GND
SDA            A4
SCL            A5
```

### Status LED
```
LED (+)         D13 (built-in)
LED (-)         GND
```

## Circuit Diagram

```
                    +------------------+
                    |                  |
  Moisture Sensor   |   Arduino UNO    |    Relay Module
  +-------------+   |                  |   +------------+
  | VCC ------ 5V |  |                  |   | VCC --- 5V |
  | GND ----- GND |  |                  |   | GND -- GND |
  | A0 ------ A0  |  |   A0 (sensor)    |   | IN ---- D7 |
  +-------------+   |   D7 (relay)     |   +------------+
                    |   D13 (LED)      |         |
                    |                  |    +----+----+
                    |   VIN --- 5V PS  |    | NO      |
                    |   GND -- GND PS  |    |  PUMP   |
                    +------------------+    +---------+
```

## Wiring Instructions

1. **Soil Moisture Sensor:**
   - Connect VCC to Arduino 5V
   - Connect GND to Arduino GND
   - Connect analog output to A0

2. **Relay Module:**
   - Connect VCC to Arduino 5V
   - Connect GND to Arduino GND
   - Connect IN signal pin to D7

3. **Water Pump:**
   - Connect pump positive to relay NO terminal
   - Connect pump negative to relay COM terminal
   - Connect common power supply GND to Arduino GND

4. **Power:**
   - Use 5V adapter to power Arduino via VIN
   - Or power via USB from computer

## Calibration

1. Place sensor in dry soil → read raw value → set as DRY_VALUE
2. Place sensor in water → read raw value → set as WET_VALUE
3. Update threshold values in Arduino sketch accordingly

## Testing

1. Upload code to Arduino
2. Open Serial Monitor (9600 baud)
3. Observe moisture readings
4. Test with dry soil → pump should activate
5. Test with wet soil → pump should deactivate
