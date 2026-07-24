#pragma once

#include <Arduino.h>
#include "command_parser.h"

class FanController;

class SerialManager
{
public:
    explicit SerialManager(FanController& fan);

    void begin();
    void update();

private:
    CommandParser parser;

    char rxBuffer[64] = {};
    uint8_t bufferIndex = 0;
    bool bufferOverflow = false;
};