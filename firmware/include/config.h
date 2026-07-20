#pragma once

#include <Arduino.h>

namespace Config
{
    constexpr uint32_t SERIAL_BAUD = 115200;

    // Fan PWM output
    constexpr uint8_t FAN_PWM_PIN = 0;

    // Fan tachometer input
    constexpr uint8_t FAN_TACH_PIN = 1;

    // Optional status LED
    constexpr uint8_t STATUS_LED_PIN = 255; // 255 = disabled
}