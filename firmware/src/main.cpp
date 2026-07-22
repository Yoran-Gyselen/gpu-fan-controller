#include <Arduino.h>

#include "serial_manager.h"
#include "fan_controller.h"

SerialManager serial;
FanController fan;

void setup()
{
    serial.begin();

    fan.begin();
    fan.setDutyCycle(50.0f);
}

void loop()
{
    serial.update();
    fan.update();

    static uint32_t lastPrint = 0;

    if (millis() - lastPrint >= 1000)
    {
        lastPrint = millis();

        Serial.print("Duty: ");
        Serial.print(fan.getDutyCycle());
        Serial.print("%");

        Serial.print("  RPM: ");
        Serial.println(fan.getFilteredRPM());
    }
}