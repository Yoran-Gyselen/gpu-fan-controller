#include <Arduino.h>

#include "serial_manager.h"
#include "pwm_driver.h"

SerialManager serial;
PwmDriver pwm;


void setup()
{
    serial.begin();

    pwm.begin();

    pwm.setDutyCycle(50.0f);
}


void loop()
{
    serial.update();
}