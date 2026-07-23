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
    void enterEmergency(Fault fault);

    PwmDriver pwm;
    Tachometer tach;
    CommunicationMonitor communicationMonitor;

    float targetDutyCycle = 0.0f;
    float outputDutyCycle = 0.0f;

    ControllerState state = ControllerState::BOOTING;
    Fault fault = Fault::NONE;

    bool startupBoostActive = false;
    uint32_t startupBoostStart = 0;

    static constexpr uint32_t STARTUP_BOOST_TIME_MS = 500;
};