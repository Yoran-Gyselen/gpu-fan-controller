#pragma once

#include <Arduino.h>
#include <cstdint>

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
    constexpr uint32_t COMMUNICATION_TIMEOUT_MS = 3000;

    static constexpr uint32_t STARTUP_BOOST_TIME_MS = 500;

    // Stall detection
    static constexpr uint32_t STALL_DELAY_MS = 3000;
    static constexpr uint32_t RECOVERY_TIME_MS = 2000;

    static constexpr float STALL_MIN_PWM = 30.0f;

    // RPM hysteresis
    static constexpr float STALL_ENTER_RPM = 200.0f;
    static constexpr float STALL_RECOVERY_RPM = 400.0f;

    // Minimum duty cycle to avoid fan stalling
    constexpr float MIN_RUNNING_PWM = 20.0f;

    // Slew rate limiting
    constexpr float PWM_RAMP_UP_RATE = 20.0f;
    constexpr float PWM_RAMP_DOWN_RATE = 10.0f;

    constexpr float FAN_OFF_THRESHOLD = 5.0f;
}