#include "command_parser.h"

#include <cstring>
#include <cstdlib>


CommandParser::CommandParser(FanController& fanController)
    : fanController(fanController)
{
}


String CommandParser::execute(char* command)
{
    char* verb = strtok(command, " ");

    if (verb == nullptr)
    {
        return "ERROR INVALID_COMMAND";
    }


    if (strcmp(verb, "PING") == 0)
    {
        fanController.communicationReceived();

        return "PONG";
    }

    if (strcmp(verb, "HEARTBEAT") == 0)
    {
        fanController.communicationReceived();

        return "OK";
    }


    if (strcmp(verb, "SET") == 0)
    {
        char* object = strtok(nullptr, " ");

        if (object == nullptr)
        {
            return "ERROR INVALID_ARGUMENT";
        }


        if (strcmp(object, "PWM") == 0)
        {
            char* value = strtok(nullptr, " ");

            if (value == nullptr)
            {
                return "ERROR INVALID_ARGUMENT";
            }

            char* end;
            float pwm = strtof(value, &end);

            if (end == value || *end != '\0')
            {
                return "ERROR INVALID_ARGUMENT";
            }

            if (pwm < 0 || pwm > 100)
            {
                return "ERROR OUT_OF_RANGE";
            }

            fanController.setDutyCycle(pwm);
            fanController.communicationReceived();

            return "OK";
        }
    }


    return "ERROR UNKNOWN_COMMAND";
}