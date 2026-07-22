#include "fan_controller.h"

void FanController::begin()
{
    pwm.begin();
    tach.begin();
    communicationMonitor.begin();

    setDutyCycle(100.0f);
}

void FanController::update()
{
    tach.update();

    if(communicationMonitor.isTimedOut()) {
        pwm.setDutyCycle(100.0f);
    }
}

void FanController::setDutyCycle(float duty)
{
    targetDutyCycle = duty;

    outputDutyCycle = duty;
    pwm.setDutyCycle(outputDutyCycle);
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
}

float FanController::getRPM() const
{
    return tach.getRPM();
}