#pragma once

#include <Arduino.h>

class PwmDriver
{
public:
    void begin();

    void setDutyCycle(float percentage);

private:
    float dutyCycle = 0.0f;
};