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
    dutyCycle = duty;
    pwm.setDutyCycle(duty);
}

float FanController::getDutyCycle() const
{
    return dutyCycle;
}

void FanController::communicationReceived()
{
    communicationMonitor.feed();
}

float FanController::getRPM() const
{
    return tach.getRPM();
}