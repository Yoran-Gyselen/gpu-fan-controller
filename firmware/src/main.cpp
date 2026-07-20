#include <Arduino.h>

constexpr uint32_t BAUD_RATE = 115200;

void setup()
{
    Serial.begin(BAUD_RATE);
    delay(2000);

    Serial.println();
    Serial.println("=================================");
    Serial.println("P40 Fan Controller");
    Serial.println("Boot successful!");
    Serial.println("=================================");
}

void loop()
{
    Serial.println("Hello from RP2040!");
    delay(1000);
}