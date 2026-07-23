#include "fan_controller.h"

void FanController::begin()
{
    pwm.begin();
    tach.begin();
    communicationMonitor.begin();

    state = ControllerState::WAITING_FOR_HOST;

    outputDutyCycle = 100.0f;
    pwm.setDutyCycle(outputDutyCycle);
}

void FanController::update()
{
    tach.update();

    if (startupBoostActive)
    {
        if (millis() - startupBoostStart >= STARTUP_BOOST_TIME_MS)
        {
            startupBoostActive = false;

            outputDutyCycle = targetDutyCycle;
            pwm.setDutyCycle(outputDutyCycle);

            state = ControllerState::RUNNING;
        }
    }

    if (communicationMonitor.isTimedOut())
    {
        if (state != ControllerState::EMERGENCY)
        {
            enterEmergency(Fault::COMMUNICATION_TIMEOUT);
        }
    }
}

void FanController::setDutyCycle(float duty)
{
    targetDutyCycle = duty;

    if (duty < 100.0f)
    {
        startupBoostActive = true;
        startupBoostStart = millis();

        state = ControllerState::STARTING;

        outputDutyCycle = 100.0f;
        pwm.setDutyCycle(outputDutyCycle);
    }
    else
    {
        outputDutyCycle = duty;
        pwm.setDutyCycle(outputDutyCycle);
    }
}

float FanController::getTargetDutyCycle() const
{
    return targetDutyCycle;
}

float FanController::getOutputDutyCycle() const
{
    return outputDutyCycle;
}

void FanController::communicationReceived()
{
    communicationMonitor.feed();

    if (state == ControllerState::WAITING_FOR_HOST ||
        state == ControllerState::EMERGENCY)
    {
        state = ControllerState::RUNNING;

        if (fault == Fault::COMMUNICATION_TIMEOUT)
        {
            fault = Fault::NONE;
        }

        outputDutyCycle = targetDutyCycle;
        pwm.setDutyCycle(outputDutyCycle);
    }
}

float FanController::getRPM() const
{
    return tach.getRPM();
}

void FanController::enterEmergency(Fault newFault)
{
    state = ControllerState::EMERGENCY;
    fault = newFault;

    outputDutyCycle = 100.0f;
    pwm.setDutyCycle(outputDutyCycle);
}

void FanController::clearFaults()
{
    fault = Fault::NONE;
}

const char* FanController::getStateString() const
{
    switch (state)
    {
        case ControllerState::BOOTING:
            return "BOOTING";

        case ControllerState::WAITING_FOR_HOST:
            return "WAITING_FOR_HOST";

        case ControllerState::STARTING:
            return "STARTING";

        case ControllerState::RUNNING:
            return "RUNNING";

        case ControllerState::EMERGENCY:
            return "EMERGENCY";

        case ControllerState::FAULT:
            return "FAULT";
    }

    return "UNKNOWN";
}


const char* FanController::getFaultString() const
{
    switch (fault)
    {
        case Fault::NONE:
            return "NONE";

        case Fault::COMMUNICATION_TIMEOUT:
            return "COMMUNICATION_TIMEOUT";
    }

    return "UNKNOWN";
}