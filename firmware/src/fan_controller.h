#pragma once

#include <Arduino.h>

#include "pwm_driver.h"
#include "tachometer.h"
#include "communication_monitor.h"

class FanController
{
public:
    void begin();
    void update();

    void setDutyCycle(float duty);

    float getDutyCycle() const;

    void communicationReceived();

    uint32_t getRawRPM() const;
    uint32_t getFilteredRPM() const;

private:
    PwmDriver pwm;
    Tachometer tach;
    CommunicationMonitor communicationMonitor;

    float dutyCycle = 0.0f;
};