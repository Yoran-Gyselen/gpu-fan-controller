#include "pwm_driver.h"
#include "config.h"

void PwmDriver::begin()
{
    pinMode(Config::FAN_PWM_PIN, OUTPUT);

    // Start at 0%
    analogWrite(Config::FAN_PWM_PIN, 0);

    Serial.println("PWM initialized");
}


void PwmDriver::setDutyCycle(float percentage)
{
    percentage = constrain(percentage, 0.0f, 100.0f);

    dutyCycle = percentage;

    uint8_t value = map(
        percentage,
        0,
        100,
        0,
        255
    );

    analogWrite(Config::FAN_PWM_PIN, value);
}