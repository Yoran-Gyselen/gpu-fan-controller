#pragma once

enum class ControllerState
{
    BOOTING,
    WAITING_FOR_HOST,
    RUNNING,
    EMERGENCY,
    FAULT
};


enum class Fault
{
    NONE,
    COMMUNICATION_TIMEOUT
};