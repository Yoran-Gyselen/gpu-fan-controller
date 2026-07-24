#include "command_parser.h"
#include "device_info.h"
#include "protocol.h"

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


    if (strcmp(verb, Protocol::Verb::PING) == 0)
    {
        return "PONG";
    }


    if (strcmp(verb, Protocol::Verb::HEARTBEAT) == 0)
    {
        return "OK";
    }


    if (strcmp(verb, Protocol::Verb::SET) == 0)
    {
        return handleSet();
    }


    if (strcmp(verb, Protocol::Verb::GET) == 0)
    {
        return handleGet();
    }


    if (strcmp(verb, Protocol::Verb::HELP) == 0)
    {
        return handleHelp();
    }


    if (strcmp(verb, Protocol::Verb::CLEAR) == 0)
    {
        return handleClear();
    }


    return "ERROR UNKNOWN_COMMAND";
}


String CommandParser::handleSet()
{
    char* object = strtok(nullptr, " ");

    if (object == nullptr)
    {
        return "ERROR INVALID_ARGUMENT";
    }


    if (strcmp(object, Protocol::Object::PWM) == 0)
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


    return "ERROR UNKNOWN_COMMAND";
}


String CommandParser::handleGet()
{
    char* object = strtok(nullptr, " ");

    if (object == nullptr)
    {
        return "ERROR INVALID_ARGUMENT";
    }


    if (strcmp(object, Protocol::Object::PWM) == 0)
    {
        float pwm = fanController.getTargetDutyCycle();

        return "PWM VALUE=" + String(pwm, 1);
    }


    if (strcmp(object, Protocol::Object::RPM) == 0)
    {
        float rpm = fanController.getRPM();

        return "RPM VALUE=" + String(rpm, 0);
    }


    if (strcmp(object, Protocol::Object::STATUS) == 0)
    {
        float target = fanController.getTargetDutyCycle();
        float output = fanController.getOutputDutyCycle();
        float rpm = fanController.getRPM();

        return 
            "STATUS PWM_TARGET=" + String(target, 0) +
            " PWM_OUTPUT=" + String(output, 0) +
            " RPM=" + String(rpm, 0) +
            " STATE=" + String(fanController.getStateString()) +
            " FAULT=" + String(fanController.getFaultString());
    }


    if (strcmp(object, Protocol::Object::VERSION) == 0)
    {
        return "VERSION " + String(DeviceInfo::FIRMWARE);
    }


    if (strcmp(object, Protocol::Object::INFO) == 0)
    {
        return 
            "INFO" 
            " DEVICE=" + String(DeviceInfo::DEVICE) +
            " MCU=" + String(DeviceInfo::MCU) +
            " FIRMWARE=" + String(DeviceInfo::FIRMWARE) +
            " PROTOCOL=" + String(DeviceInfo::PROTOCOL);
    }


    return "ERROR UNKNOWN_COMMAND";
}


String CommandParser::handleHelp()
{
    return
        "COMMANDS "
        "PING;"
        "HELP;"
        "SET PWM <0-100>;"
        "GET PWM;"
        "GET RPM;"
        "GET STATUS;"
        "GET VERSION;"
        "GET INFO;"
        "HEARTBEAT";
}


String CommandParser::handleClear()
{
    char* object = strtok(nullptr, " ");

    if (object == nullptr)
    {
        return "ERROR INVALID_ARGUMENT";
    }


    if (strcmp(object, Protocol::Object::FAULTS) == 0)
    {
        fanController.clearFaults();

        return "OK";
    }


    return "ERROR UNKNOWN_COMMAND";
}


void CommandParser::communicationReceived()
{
    fanController.communicationReceived();
}