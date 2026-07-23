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
    void enterRecovering();
    void enterEmergency(Fault fault);
    void enterFault(Fault fault);

    PwmDriver pwm;
    Tachometer tach;
    CommunicationMonitor communicationMonitor;

    float targetDutyCycle = 0.0f;
    float outputDutyCycle = 0.0f;

    ControllerState state = ControllerState::BOOTING;
    Fault fault = Fault::NONE;

    // Startup boost
    bool startupBoostActive = false;
    uint32_t startupBoostStart = 0;

    // Stall detection
    bool stallDetectionActive = false;
    uint32_t stallStartTime = 0;

    // Recovery
    uint32_t recoveryStartTime = 0;

    static constexpr uint32_t STARTUP_BOOST_TIME_MS = 500;

    static constexpr uint32_t STALL_DELAY_MS = 3000;
    static constexpr uint32_t RECOVERY_TIME_MS = 2000;

    static constexpr float STALL_MIN_PWM = 30.0f;
    static constexpr float STALL_MIN_RPM = 200.0f;
};