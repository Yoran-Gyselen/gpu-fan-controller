#include "command_parser.h"

#include <cstring>

CommandParser::CommandParser(FanController& fanController)
    : fanController(fanController)
{
}

String CommandParser::execute(const char* command)
{
    if (strcmp(command, "PING") == 0)
    {
        fanController.communicationReceived();

        return "PONG";
    }

    return "ERROR UNKNOWN_COMMAND";
}