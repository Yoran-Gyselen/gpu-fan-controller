#pragma once

#include <cstdint>

namespace DeviceInfo
{
    inline constexpr char DEVICE[] = "GPU_FAN_CONTROLLER";
    inline constexpr char MCU[] = "RP2040";

    inline constexpr char FIRMWARE[] = "1.0.0";
    inline constexpr uint8_t PROTOCOL = 1;
}