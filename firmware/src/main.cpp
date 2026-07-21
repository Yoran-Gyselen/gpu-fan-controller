#include <Arduino.h>

#include "serial_manager.h"
#include "pwm_driver.h"
#include "tachometer.h"

#include "config.h"

SerialManager serial;
PwmDriver pwm;
Tachometer tach;


void setup()
{
    serial.begin();

    pwm.begin();
    pwm.setDutyCycle(50);

    tach.begin();
}

void loop()
{
    serial.update();

    tach.update();

    Serial.print("Raw RPM: ");
    Serial.print(tach.getRawRPM());

    Serial.print("   Filtered RPM: ");
    Serial.println(tach.getFilteredRPM());
}