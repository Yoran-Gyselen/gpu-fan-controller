#pragma once

#include "fan_controller.h"

class CommandParser
{
public:
    explicit CommandParser(FanController& fanController);

    String execute(char* command);

    void communicationReceived();

private:
    String handleSet();
    String handleGet();
    String handleHelp();
    String handleClear();

    FanController& fanController;
};