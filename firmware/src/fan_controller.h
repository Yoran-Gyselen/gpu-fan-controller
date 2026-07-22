#pragma once

#include <Arduino.h>

#include "pwm_driver.h"
#include "tachometer.h"

class FanController
{
public:
    void begin();
    void update();

    void setDutyCycle(float duty);

    float getDutyCycle() const;

    uint32_t getRawRPM() const;
    uint32_t getFilteredRPM() const;

private:
    PwmDriver pwm;
    Tachometer tach;

    float dutyCycle = 0.0f;
};