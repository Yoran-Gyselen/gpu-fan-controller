#pragma once

#include <Arduino.h>
#include <cmath>

class Tachometer
{
public:
    void begin();
    void update();

    float getRPM() const;

private:
    static void interruptHandler();

    static volatile uint32_t pulseCount;
    static volatile bool previousState;

    uint32_t rawRPM = 0;
    float filteredRPM = NAN;

    uint32_t lastMeasurement = 0;
};