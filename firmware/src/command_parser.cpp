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
        return "PONG";
    }

    if (strcmp(verb, "HEARTBEAT") == 0)
    {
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

            return "OK";
        }
    }

    if (strcmp(verb, "GET") == 0)
    {
        char* object = strtok(nullptr, " ");

        if (object == nullptr)
        {
            return "ERROR INVALID_ARGUMENT";
        }


        if (strcmp(object, "PWM") == 0)
        {
            float pwm = fanController.getDutyCycle();

            return "PWM VALUE=" + String(pwm, 1);
        }

        if (strcmp(object, "RPM") == 0)
        {
            float rpm = fanController.getRPM();

            return "RPM VALUE=" + String(rpm, 0);
        }
    }


    return "ERROR UNKNOWN_COMMAND";
}

void CommandParser::communicationReceived()
{
    fanController.communicationReceived();
}