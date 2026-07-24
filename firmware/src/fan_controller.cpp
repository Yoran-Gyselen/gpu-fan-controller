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

    // Determine desired output
    float desiredOutput = targetDutyCycle;


    // Apply startup boost
    if (startupBoostActive)
    {
        desiredOutput = 100.0f;

        if (millis() - startupBoostStart >= Config::STARTUP_BOOST_TIME_MS)
        {
            startupBoostActive = false;
            enterRunning();
        }
    }
    else
    {
        // Fan off threshold
        if (desiredOutput <= Config::FAN_OFF_THRESHOLD)
        {
            desiredOutput = 0.0f;
        }
        // Minimum running PWM
        else if (desiredOutput < Config::MIN_RUNNING_PWM)
        {
            desiredOutput = Config::MIN_RUNNING_PWM;
        }
    }


    // Only normal operation goes through ramp limiting
    if (state != ControllerState::EMERGENCY)
    {
        if (startupBoostActive)
        {
            outputDutyCycle = 100.0f;
            pwm.setDutyCycle(100.0f);
        }
        else
        {
            applyOutputDutyCycle(desiredOutput);
        }
    }


    // Stall detection
    if (state == ControllerState::RUNNING)
    {
        if (targetDutyCycle >= Config::STALL_MIN_PWM)
        {
            float rpm = tach.getRPM();

            if (!stallDetected &&
                rpm < Config::STALL_ENTER_RPM)
            {
                stallDetected = true;
            }
            else if (stallDetected &&
                    rpm > Config::STALL_RECOVERY_RPM)
            {
                stallDetected = false;
            }

            if (stallDetected)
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
        else
        {
            stallDetected = false;
            stallDetectionActive = false;
        }
    }


    // Recovery handling
    if (state == ControllerState::RECOVERING)
    {
        if (millis() - recoveryStartTime >= Config::RECOVERY_TIME_MS)
        {
            if (tach.getRPM() >= Config::STALL_RECOVERY_RPM)
            {
                enterRunning();
            }
            else
            {
                enterFault(Fault::FAN_STALL);
            }
        }
    }


    // Communication watchdog
    if (communicationMonitor.isTimedOut() &&
        state != ControllerState::EMERGENCY)
    {
        enterEmergency(Fault::COMMUNICATION_TIMEOUT);
    }
}


void FanController::setDutyCycle(float duty)
{
    if (duty < 0.0f)
    {
        duty = 0.0f;
    }

    if (duty > 100.0f)
    {
        duty = 100.0f;
    }

    targetDutyCycle = duty;


    // Start boost when going from stopped to running
    if (outputDutyCycle == 0.0f &&
        targetDutyCycle > Config::FAN_OFF_THRESHOLD)
    {
        enterStarting();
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
        if (targetDutyCycle <= Config::FAN_OFF_THRESHOLD)
        {
            enterWaitingForHost();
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


void FanController::applyOutputDutyCycle(float duty)
{
    if (duty == 0)
    {
        outputDutyCycle = 0;
        pwm.setDutyCycle(0);
        return;
    }

    uint32_t now = millis();

    if (lastOutputUpdate == 0)
    {
        lastOutputUpdate = now;
    }

    float elapsedSeconds =
        (now - lastOutputUpdate) / 1000.0f;

    float maxIncrease =
        Config::PWM_RAMP_UP_RATE * elapsedSeconds;

    float maxDecrease =
        Config::PWM_RAMP_DOWN_RATE * elapsedSeconds;


    if (duty > outputDutyCycle)
    {
        outputDutyCycle += maxIncrease;

        if (outputDutyCycle > duty)
        {
            outputDutyCycle = duty;
        }
    }
    else if (duty < outputDutyCycle)
    {
        outputDutyCycle -= maxDecrease;

        if (outputDutyCycle < duty)
        {
            outputDutyCycle = duty;
        }
    }


    lastOutputUpdate = now;

    pwm.setDutyCycle(outputDutyCycle);
}


ControllerState FanController::getState() const
{
    return state;
}


Fault FanController::getFault() const
{
    return fault;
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


void FanController::clearFaults()
{
    fault = Fault::NONE;

    if (state == ControllerState::FAULT)
    {
        state = ControllerState::WAITING_FOR_HOST;
        startupBoostActive = false;

        outputDutyCycle = 0;
        pwm.setDutyCycle(outputDutyCycle);
    }
}


void FanController::enterWaitingForHost()
{
    state = ControllerState::WAITING_FOR_HOST;
    fault = Fault::NONE;

    startupBoostActive = false;
    outputDutyCycle = 0;
    pwm.setDutyCycle(outputDutyCycle);
}


void FanController::enterStarting()
{
    state = ControllerState::STARTING;
    fault = Fault::NONE;

    startupBoostActive = true;
    startupBoostStart = millis();
}


void FanController::enterRunning()
{
    state = ControllerState::RUNNING;
    fault = Fault::NONE;

    startupBoostActive = false;
    stallDetectionActive = false;
    stallDetected = false;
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
}


void FanController::enterRecovering()
{
    state = ControllerState::RECOVERING;
    fault = Fault::FAN_STALL;

    stallDetectionActive = false;

    recoveryStartTime = millis();
}