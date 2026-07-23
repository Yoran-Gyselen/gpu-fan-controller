#include "tachometer.h"
#include "config.h"

#include <hardware/gpio.h>

volatile uint32_t Tachometer::pulseCount = 0;
volatile bool Tachometer::previousState = true;

void Tachometer::interruptHandler()
{
    bool currentState = gpio_get(Config::FAN_TACH_PIN);

    // Count only HIGH -> LOW transitions
    if (previousState && !currentState)
    {
        pulseCount++;
    }

    previousState = currentState;
}

void Tachometer::begin()
{
    pinMode(Config::FAN_TACH_PIN, INPUT_PULLUP);

    previousState = gpio_get(Config::FAN_TACH_PIN);

    attachInterrupt(
        digitalPinToInterrupt(Config::FAN_TACH_PIN),
        interruptHandler,
        CHANGE
    );

    rawRPM = 0;
    filteredRPM = 0.0f;
    lastMeasurement = millis();
}

void Tachometer::update()
{
    const uint32_t now = millis();

    if (now - lastMeasurement < Config::TACH_UPDATE_INTERVAL_MS)
    {
        return;
    }

    noInterrupts();
    uint32_t pulses = pulseCount;
    pulseCount = 0;
    interrupts();

    rawRPM =
        (pulses * 60000UL) /
        (
            Config::FAN_PULSES_PER_REVOLUTION *
            Config::TACH_UPDATE_INTERVAL_MS
        );

    if (pulses == 0)
    {
        // Fan has completely stopped.
        // Skip the EMA so the controller immediately knows RPM is zero.
        filteredRPM = 0.0f;
    }
    else
    {
        filteredRPM +=
            Config::RPM_FILTER_ALPHA *
            (static_cast<float>(rawRPM) - filteredRPM);
    }

    lastMeasurement = now;
}

float Tachometer::getRPM() const
{
    return filteredRPM;
}