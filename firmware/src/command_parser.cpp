#include "command_parser.h"
#include "device_info.h"
#include "protocol.h"

#include <cstring>
#include <cstdlib>
#include <cstdio>


CommandParser::CommandParser(FanController& fanController)
    : fanController(fanController)
{
}


void CommandParser::execute(char* command, char* response, size_t responseSize)
{
    char* verb = strtok(command, " ");

    if (verb == nullptr)
    {
        snprintf(response, responseSize, "ERROR INVALID_COMMAND");
        return;
    }

    if (strcmp(verb, Protocol::Verb::PING) == 0)
    {
        snprintf(response, responseSize, "PONG");
        return;
    }

    if (strcmp(verb, Protocol::Verb::HEARTBEAT) == 0)
    {
        snprintf(response, responseSize, "OK");
        return;
    }

    if (strcmp(verb, Protocol::Verb::SET) == 0)
    {
        handleSet(response, responseSize);
        return;
    }

    if (strcmp(verb, Protocol::Verb::GET) == 0)
    {
        handleGet(response, responseSize);
        return;
    }

    if (strcmp(verb, Protocol::Verb::HELP) == 0)
    {
        handleHelp(response, responseSize);
        return;
    }

    if (strcmp(verb, Protocol::Verb::CLEAR) == 0)
    {
        handleClear(response, responseSize);
        return;
    }

    snprintf(response, responseSize, "ERROR UNKNOWN_COMMAND");
}


void CommandParser::handleSet(char* response, size_t responseSize)
{
    char* object = strtok(nullptr, " ");

    if (object == nullptr)
    {
        snprintf(response, responseSize, "ERROR INVALID_ARGUMENT");
        return;
    }

    if (strcmp(object, Protocol::Object::PWM) == 0)
    {
        char* value = strtok(nullptr, " ");

        if (value == nullptr)
        {
            snprintf(response, responseSize, "ERROR INVALID_ARGUMENT");
            return;
        }

        char* end;
        float pwm = strtof(value, &end);

        if (end == value || *end != '\0')
        {
            snprintf(response, responseSize, "ERROR INVALID_ARGUMENT");
            return;
        }

        if (pwm < 0.0f || pwm > 100.0f)
        {
            snprintf(response, responseSize, "ERROR OUT_OF_RANGE");
            return;
        }

        fanController.setDutyCycle(pwm);
        snprintf(response, responseSize, "OK");
        return;
    }

    snprintf(response, responseSize, "ERROR UNKNOWN_COMMAND");
}


void CommandParser::handleGet(char* response, size_t responseSize)
{
    char* object = strtok(nullptr, " ");

    if (object == nullptr)
    {
        snprintf(response, responseSize, "ERROR INVALID_ARGUMENT");
        return;
    }

    if (strcmp(object, Protocol::Object::PWM) == 0)
    {
        float pwm = fanController.getTargetDutyCycle();
        snprintf(response, responseSize, "PWM VALUE=%.1f", pwm);
        return;
    }

    if (strcmp(object, Protocol::Object::RPM) == 0)
    {
        float rpm = fanController.getRPM();
        snprintf(response, responseSize, "RPM VALUE=%.0f", rpm);
        return;
    }

    if (strcmp(object, Protocol::Object::STATUS) == 0)
    {
        float target = fanController.getTargetDutyCycle();
        float output = fanController.getOutputDutyCycle();
        float rpm = fanController.getRPM();
        snprintf(
            response,
            responseSize,
            "STATUS PWM_TARGET=%.0f PWM_OUTPUT=%.0f RPM=%.0f STATE=%s FAULT=%s",
            target,
            output,
            rpm,
            fanController.getStateString(),
            fanController.getFaultString()
        );
        return;
    }

    if (strcmp(object, Protocol::Object::VERSION) == 0)
    {
        snprintf(response, responseSize, "VERSION %s", DeviceInfo::FIRMWARE);
        return;
    }

    if (strcmp(object, Protocol::Object::INFO) == 0)
    {
        snprintf(
            response,
            responseSize,
            "INFO DEVICE=%s MCU=%s FIRMWARE=%s PROTOCOL=%u",
            DeviceInfo::DEVICE,
            DeviceInfo::MCU,
            DeviceInfo::FIRMWARE,
            static_cast<unsigned>(DeviceInfo::PROTOCOL)
        );
        return;
    }

    snprintf(response, responseSize, "ERROR UNKNOWN_COMMAND");
}


void CommandParser::handleHelp(char* response, size_t responseSize)
{
    snprintf(
        response,
        responseSize,
        "COMMANDS PING;HELP;SET PWM <0-100>;GET PWM;GET RPM;GET STATUS;GET VERSION;GET INFO;HEARTBEAT"
    );
}


void CommandParser::handleClear(char* response, size_t responseSize)
{
    char* object = strtok(nullptr, " ");

    if (object == nullptr)
    {
        snprintf(response, responseSize, "ERROR INVALID_ARGUMENT");
        return;
    }

    if (strcmp(object, Protocol::Object::FAULTS) == 0)
    {
        fanController.clearFaults();
        snprintf(response, responseSize, "OK");
        return;
    }

    snprintf(response, responseSize, "ERROR UNKNOWN_COMMAND");
}


void CommandParser::communicationReceived()
{
    fanController.communicationReceived();
}