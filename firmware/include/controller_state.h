#pragma once

enum class ControllerState
{
    BOOTING,
    WAITING_FOR_HOST,
    STARTING,
    RUNNING,
    RECOVERING,
    EMERGENCY,
    FAULT
};


enum class Fault
{
    NONE,
    COMMUNICATION_TIMEOUT,
    FAN_STALL
};