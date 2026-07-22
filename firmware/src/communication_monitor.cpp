#include "communication_monitor.h"
#include "config.h"


void CommunicationMonitor::begin()
{
    lastCommunication = millis();
}


void CommunicationMonitor::feed()
{
    lastCommunication = millis();
}


bool CommunicationMonitor::isTimedOut() const
{
    return (
        millis() - lastCommunication >
        Config::COMMUNICATION_TIMEOUT_MS
    );
}