#pragma once

#include <Arduino.h>

namespace Config
{
    // Serial
    constexpr uint32_t SERIAL_BAUD = 115200;

    // PWM
    constexpr uint8_t FAN_PWM_PIN = 2;
    constexpr uint16_t PWM_WRAP = 4999;
    constexpr float PWM_CLOCK_DIVIDER = 1.0f;

    // Tachometer
    constexpr uint8_t FAN_TACH_PIN = 3;

    constexpr uint8_t FAN_PULSES_PER_REVOLUTION = 2;

    constexpr uint32_t TACH_UPDATE_INTERVAL_MS = 250;

    // Exponential Moving Average
    constexpr float RPM_FILTER_ALPHA = 0.20f;

    // Communication monitor
    constexpr uint32_t COMMUNICATION_TIMEOUT_MS = 10000;
}