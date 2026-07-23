#include "fan_controller.h"
#include "config.h"

void FanController::begin()
{
    pwm.begin();
    tach.begin();
    communicationMonitor.begin();

    enterWaitingForHost();
}

void FanController::update()
{
    tach.update();

    if (startupBoostActive &&
        millis() - startupBoostStart >= Config::STARTUP_BOOST_TIME_MS)
    {
        enterRunning();
    }

    if (state == ControllerState::RUNNING)
    {
        if (targetDutyCycle >= Config::STALL_MIN_PWM &&
            tach.getRPM() < Config::STALL_MIN_RPM)
        {
            if (!stallDetectionActive)
            {
                stallDetectionActive = true;
                stallStartTime = millis();
            }
            else if (millis() - stallStartTime >= Config::STALL_DELAY_MS)
            {
                enterRecovering();
            }
        }
        else
        {
            stallDetectionActive = false;
        }
    }

    if (state == ControllerState::RECOVERING)
    {
        if (millis() - recoveryStartTime >= Config::RECOVERY_TIME_MS)
        {
            if (tach.getRPM() >= Config::STALL_MIN_RPM)
            {
                enterRunning();
            }
            else
            {
                enterFault(Fault::FAN_STALL);
            }
        }
    }

    if (communicationMonitor.isTimedOut() &&
        state != ControllerState::EMERGENCY)
    {
        enterEmergency(Fault::COMMUNICATION_TIMEOUT);
    }
}

void FanController::setDutyCycle(float duty)
{
    targetDutyCycle = duty;

    if (duty <= 5.0f)
    {
        outputDutyCycle = 0.0f;
        pwm.setDutyCycle(outputDutyCycle);

        return;
    }

    if (duty < Config::MIN_RUNNING_PWM)
    {
        outputDutyCycle = Config::MIN_RUNNING_PWM;
    }
    else
    {
        outputDutyCycle = duty;
    }

    enterStarting();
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
        if (targetDutyCycle >= 100.0f)
        {
            enterRunning();
        }
        else
        {
            enterStarting();
        }
    }
}

float FanController::getRPM() const
{
    return tach.getRPM();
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
        
        case ControllerState::RECOVERING:
            return "RECOVERING";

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
        
        case Fault::FAN_STALL:
            return "FAN_STALL";
    }

    return "UNKNOWN";
}

void FanController::enterWaitingForHost()
{
    state = ControllerState::WAITING_FOR_HOST;
    fault = Fault::NONE;

    startupBoostActive = false;

    outputDutyCycle = 100.0f;
    pwm.setDutyCycle(outputDutyCycle);
}

void FanController::enterStarting()
{
    state = ControllerState::STARTING;
    fault = Fault::NONE;

    startupBoostActive = true;
    startupBoostStart = millis();

    outputDutyCycle = 100.0f;
    pwm.setDutyCycle(outputDutyCycle);
}

void FanController::enterRunning()
{
    state = ControllerState::RUNNING;
    fault = Fault::NONE;

    startupBoostActive = false;
    stallDetectionActive = false;

    if (targetDutyCycle < Config::MIN_RUNNING_PWM)
    {
        outputDutyCycle = Config::MIN_RUNNING_PWM;
    }
    else
    {
        outputDutyCycle = targetDutyCycle;
    }

    pwm.setDutyCycle(outputDutyCycle);
}

void FanController::enterEmergency(Fault newFault)
{
    state = ControllerState::EMERGENCY;
    fault = newFault;

    startupBoostActive = false;

    outputDutyCycle = 100.0f;
    pwm.setDutyCycle(outputDutyCycle);
}

void FanController::enterFault(Fault newFault)
{
    state = ControllerState::FAULT;
    fault = newFault;

    startupBoostActive = false;
    stallDetectionActive = false;

    outputDutyCycle = 100.0f;
    pwm.setDutyCycle(outputDutyCycle);
}

void FanController::enterRecovering()
{
    state = ControllerState::RECOVERING;
    fault = Fault::FAN_STALL;

    stallDetectionActive = false;
    
    recoveryStartTime = millis();

    outputDutyCycle = 100.0f;
    pwm.setDutyCycle(outputDutyCycle);
}