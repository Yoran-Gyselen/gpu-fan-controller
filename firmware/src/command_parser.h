#pragma once

#include <Arduino.h>

#include "fan_controller.h"

class CommandParser
{
public:
    explicit CommandParser(FanController& fanController);

    String execute(const char* command);

private:
    FanController& fanController;
};