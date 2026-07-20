#include <Arduino.h>
#include "serial_manager.h"

SerialManager serial;

void setup()
{
    serial.begin();
}

void loop()
{
    serial.update();
}