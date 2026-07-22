#pragma once

#include <Arduino.h>

class CommunicationMonitor
{
public:
    void begin();

    // Call whenever valid communication is received
    void feed();

    // Returns true if the host stopped communicating
    bool isTimedOut() const;

private:
    uint32_t lastCommunication = 0;
};