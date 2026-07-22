#include <Arduino.h>

#include "serial_manager.h"
#include "fan_controller.h"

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

    static uint32_t last = 0;

    if (millis() - last > 500)
    {
        last = millis();

        Serial.println("Heartbeat");
        fan.communicationReceived();
    }
}