#include "serial_manager.h"
#include "config.h"
#include "command_parser.h"

SerialManager::SerialManager(FanController& fan) 
    : parser(fan)
{
}

void SerialManager::begin()
{
    Serial.begin(Config::SERIAL_BAUD);
    bufferIndex = 0;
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

            String response = parser.execute(rxBuffer);

            if (!response.startsWith("ERROR"))
            {
                parser.communicationReceived();
            }

            Serial.println(response);

            bufferIndex = 0;
            memset(rxBuffer, 0, sizeof(rxBuffer));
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