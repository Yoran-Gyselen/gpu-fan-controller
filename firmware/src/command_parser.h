#pragma once

#include "fan_controller.h"
#include <cstddef>

class CommandParser
{
public:
    explicit CommandParser(FanController& fanController);

    void execute(char* command, char* response, size_t responseSize);

    void communicationReceived();

private:
    void handleSet(char* response, size_t responseSize);
    void handleGet(char* response, size_t responseSize);
    void handleHelp(char* response, size_t responseSize);
    void handleClear(char* response, size_t responseSize);

    FanController& fanController;
};