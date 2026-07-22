#include <Arduino.h>

#include "fan_controller.h"
#include "serial_manager.h"

FanController fan;
SerialManager serial(fan);

void setup()
{
    serial.begin();

    fan.begin();
    fan.setDutyCycle(50.0f);
}

void loop()
{
    fan.update();
    serial.update();
}