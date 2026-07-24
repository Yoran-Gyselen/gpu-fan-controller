#pragma once

#include <cstdint>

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

    void clearFaults();

    float getTargetDutyCycle() const;
    float getOutputDutyCycle() const;
    float getRPM() const;

    ControllerState getState() const;
    Fault getFault() const;

    const char* getStateString() const;
    const char* getFaultString() const;

private:
    void enterWaitingForHost();
    void enterStarting();
    void enterRunning();
    void enterRecovering();
    void enterEmergency(Fault fault);
    void enterFault(Fault fault);

    void applyOutputDutyCycle(float duty);

    PwmDriver pwm;
    Tachometer tach;
    CommunicationMonitor communicationMonitor;

    float targetDutyCycle = 0.0f;
    float outputDutyCycle = 0.0f;

    ControllerState state = ControllerState::BOOTING;
    Fault fault = Fault::NONE;

    bool startupBoostActive = false;
    uint32_t startupBoostStart = 0;

    bool stallDetected = false;

    bool stallDetectionActive = false;
    uint32_t stallStartTime = 0;

    uint32_t recoveryStartTime = 0;

    uint32_t lastOutputUpdate = 0;
};