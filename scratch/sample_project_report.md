# Smart Agriculture Soil & Climate Monitoring System

## Overview
This engineering project develops an autonomous IoT telemetry node to monitor soil moisture and environmental climate metrics.

## Hardware Architecture & Circuit
The project utilizes:
- Arduino Uno R3 as the primary microcontroller
- DHT11 temperature and humidity sensor
- Soil Moisture Sensor

### Pin Wiring Connections
- DHT11.VCC to Arduino.5V
- DHT11.GND to Arduino.GND
- DHT11.DATA to Arduino.D2
- Soil_Moisture.VCC to Arduino.5V
- Soil_Moisture.GND to Arduino.GND
- Soil_Moisture.SIG to Arduino.A0

## System Telemetry & Performance
System uptime and transmission benchmarks:
- 2023 -> 45
- 2024 -> 85
- 2025 -> 140
