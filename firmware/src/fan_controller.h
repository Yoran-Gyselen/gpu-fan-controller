#pragma once

#include "pwm_driver.h"
#include "tachometer.h"
#include "communication_monitor.h"
#include "controller_state.h"

class FanController
{
public:
    void begin();
    void update();

    void setDutyCycle(float duty);
    void communicationReceived();

    float getTargetDutyCycle() const;
    float getOutputDutyCycle() const;
    float getRPM() const;

    ControllerState getState() const;
    Fault getFault() const;

private:
    PwmDriver pwm;
    Tachometer tach;
    CommunicationMonitor communicationMonitor;

    float targetDutyCycle = 0.0f;
    float outputDutyCycle = 0.0f;

    ControllerState state = ControllerState::BOOTING;
    Fault fault = Fault::NONE;
};