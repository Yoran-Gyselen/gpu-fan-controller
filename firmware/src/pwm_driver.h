#pragma once

#include <Arduino.h>

class PwmDriver
{
public:
    void begin();

    void setDutyCycle(float percentage);

private:
    uint slice = 0;
    uint channel = 0;

    float dutyCycle = 0.0f;
};