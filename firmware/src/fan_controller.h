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
    void communicationReceived();

    float getDutyCycle() const;
    float getRPM() const;

private:
    PwmDriver pwm;
    Tachometer tach;
    CommunicationMonitor communicationMonitor;

    float dutyCycle = 0.0f;
};