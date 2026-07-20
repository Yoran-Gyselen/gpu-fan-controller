#pragma once

#include <Arduino.h>

namespace Config
{
    constexpr uint32_t SERIAL_BAUD = 115200;

    // Fan PWM output
    constexpr uint8_t FAN_PWM_PIN = 2;

    // PWM timing configuration
    constexpr uint16_t PWM_WRAP = 4999;
    constexpr float PWM_CLOCK_DIVIDER = 1.0f;
}