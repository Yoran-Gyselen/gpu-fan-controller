#include "serial_manager.h"
#include "config.h"

SerialManager::SerialManager(FanController& fan) : fan(fan)
{
}

void SerialManager::begin()
{
    Serial.begin(Config::SERIAL_BAUD);
    delay(2000);

    Serial.println();
    Serial.println("=================================");
    Serial.println("P40 Fan Controller");
    Serial.println("Firmware version 0.1.0");
    Serial.println("=================================");
}

void SerialManager::update()
{
    static uint32_t lastPrint = 0;

    if (millis() - lastPrint >= 1000)
    {
        lastPrint = millis();
        Serial.println("Running...");
    }
}