#include "serial_manager.h"
#include "config.h"
#include "command_parser.h"

#include <cstring>

SerialManager::SerialManager(FanController& fan)
    : parser(fan)
{
}

void SerialManager::begin()
{
    Serial.begin(Config::SERIAL_BAUD);
    bufferIndex = 0;
    bufferOverflow = false;
}

void SerialManager::update()
{
    while (Serial.available())
    {
        char c = Serial.read();

        if (c == '\r')
        {
            continue;
        }

        if (c == '\n')
        {
            rxBuffer[bufferIndex] = '\0';

            if (bufferOverflow)
            {
                Serial.println("ERROR BUFFER_OVERFLOW");
                bufferIndex = 0;
                bufferOverflow = false;
                continue;
            }

            char response[128] = {};
            parser.execute(rxBuffer, response, sizeof(response));

            if (response[0] != '\0' && strncmp(response, "ERROR", 5) != 0)
            {
                parser.communicationReceived();
            }

            Serial.println(response);

            bufferIndex = 0;
            memset(rxBuffer, 0, sizeof(rxBuffer));
            continue;
        }
        else
        {
            if (bufferIndex < sizeof(rxBuffer) - 1)
            {
                rxBuffer[bufferIndex++] = c;
            }
        }
    }
}