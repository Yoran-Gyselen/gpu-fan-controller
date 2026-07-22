#pragma once

#include <Arduino.h>
#include "fan_controller.h"

class SerialManager
{
public:
    explicit SerialManager(FanController& fan);

    void begin();
    void update();
private:
    FanController& fan;
};