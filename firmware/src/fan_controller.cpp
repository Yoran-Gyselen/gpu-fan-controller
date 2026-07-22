#include "fan_controller.h"

void FanController::begin()
{
    pwm.begin();
    tach.begin();

    setDutyCycle(0);
}

void FanController::update()
{
    tach.update();
}

void FanController::setDutyCycle(float duty)
{
    dutyCycle = constrain(duty, 0.0f, 100.0f);

    pwm.setDutyCycle(dutyCycle);
}

float FanController::getDutyCycle() const
{
    return dutyCycle;
}

uint32_t FanController::getRawRPM() const
{
    return tach.getRawRPM();
}

uint32_t FanController::getFilteredRPM() const
{
    return tach.getFilteredRPM();
}