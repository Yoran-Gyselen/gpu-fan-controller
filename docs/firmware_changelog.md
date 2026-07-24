# Firmware Changelog & Roadmap

This document tracks the evolution of the RP2040 GPU fan controller firmware.

The firmware is intentionally responsible for only one task:

> Safely execute a requested PWM value, monitor the fan, and always fail into a safe cooling state.

High-level cooling decisions (GPU temperature, fan curves, etc.) belong to the Linux host daemon.

---

# v1.0.0 — Initial Stable Release

## Overview

The first stable release implements a complete standalone PWM fan controller for a 4-pin PC fan.

The controller provides:

* Reliable PWM fan control
* RPM monitoring
* Automatic startup handling
* Stall detection and recovery
* Communication watchdog
* Emergency failsafe mode
* Fault management
* USB serial protocol

---

# Implemented

## Hardware

Supported hardware:

### MCU

* RP2040
* USB CDC Serial
* Hardware PWM
* Hardware timers

### Fan

Target hardware:

* Arctic P12 Pro PST 120 mm

Supported interface:

* PWM input
* Tachometer feedback

---

## PWM Control

Implemented:

* 25 kHz PWM output
* 0–100% requested PWM
* Minimum running PWM
* Immediate fan-off handling
* Startup boost
* Separate ramp-up and ramp-down limiting

---

## RPM Monitoring

Implemented:

* Tachometer interrupt handling
* Pulse counting
* RPM calculation
* Exponential Moving Average (EMA) filtering
* Immediate zero-RPM detection

---

## Safety

Implemented:

### Communication watchdog

Loss of communication causes:

```text
RUNNING
    ↓
EMERGENCY
    ↓
100% PWM
```

---

### Stall detection

Detects when:

* PWM is above the configured threshold
* RPM remains below the configured minimum

Recovery sequence:

```text
RUNNING
    ↓
RECOVERING
    ↓
RUNNING
```

If recovery fails:

```text
FAULT
```

---

### Fault handling

Implemented faults:

* NONE
* COMMUNICATION_TIMEOUT
* FAN_STALL

Manual recovery:

```text
CLEAR FAULTS
```

---

## Controller State Machine

Implemented states:

* BOOTING
* WAITING_FOR_HOST
* STARTING
* RUNNING
* RECOVERING
* FAULT
* EMERGENCY

---

## Serial Protocol

Implemented commands:

### Control

* SET PWM

### Monitoring

* GET PWM
* GET RPM
* GET STATUS
* GET VERSION
* GET INFO

### Diagnostics

* HELP
* PING

### Host Communication

* HEARTBEAT

### Fault Management

* CLEAR FAULTS

---

## Architecture

Current firmware consists of:

* FanController
* PWM Driver
* Tachometer
* Communication Monitor
* Serial Manager
* Command Parser

Configuration is centralized in:

```text
config.h
```

---

# Future Roadmap

The firmware is considered feature-complete for its intended purpose.

Future work should focus on improving reliability, diagnostics and maintainability rather than adding new functionality.

---

# Reliability

## Hardware Watchdog

Add the RP2040 hardware watchdog.

Purpose:

* Recover automatically if firmware ever locks up.
* Detect watchdog resets.
* Report reset reason.

---

## Boot Self-Test

Perform a basic self-test during startup.

Possible checks:

* PWM driver initialized
* Tachometer initialized
* Configuration valid
* Communication monitor initialized

If initialization fails:

```text
BOOTING
    ↓
FAULT
```

---

## Hysteresis Evaluation

The original specification proposed PWM hysteresis.

After implementing:

* minimum running PWM
* ramp limiting
* RPM filtering

additional hysteresis may no longer provide meaningful benefits.

Future work:

* Evaluate through real-world testing.
* Only implement if it measurably improves stability.

---

# Diagnostics

## Runtime Statistics

Maintain counters such as:

* Uptime
* Startup count
* Stall count
* Recovery count
* Communication timeout count

Possible command:

```text
GET STATS
```

---

## Extended Status

Current status already reports:

* Target PWM
* Output PWM
* RPM
* State
* Fault

Future additions could include:

* Uptime
* Reset reason
* Firmware build date

without changing the overall protocol design.

---

## Fault History

Maintain a history of recent faults for debugging.

Examples:

* Previous fault
* Number of occurrences
* Time since last occurrence

---

# Configuration

## Runtime Configuration

Currently all configuration is compiled into:

```text
config.h
```

Future versions may support changing selected parameters through the serial protocol.

Examples:

```text
SET STARTBOOST 100 500
SET CONFIG MIN_PWM 20
SET CONFIG RAMP_UP 20
SET CONFIG STALL_DELAY 3000
```

---

## Persistent Configuration

Allow runtime configuration to be stored in flash memory.

Example:

```text
SAVE CONFIG
```

---

# Engineering Improvements

## Unit Tests

Move part of the firmware logic to host-side unit tests.

This would allow:

* State machine testing
* Stall detection testing
* Recovery testing
* Command parser testing

without requiring physical hardware.

---

## Configuration Refactor

Replace direct use of global configuration values with a configuration object where appropriate.

Benefits:

* Easier testing
* Cleaner interfaces
* Better maintainability

---

## State Machine Cleanup

Continue separating state transitions from state behavior.

Long-term goal:

Each state should have clearly defined:

* Entry actions
* Update behavior
* Exit actions

making the controller easier to extend and reason about.

---

## Debug Logging

Add an optional compile-time debug mode.

Example:

```text
Entering STARTING
Recovery succeeded
Communication timeout
```

Disabled in release builds.

---

## General Code Quality

Continue improving:

* Code readability
* Naming consistency
* Separation of responsibilities
* Documentation
* Testability

without changing external behavior.

---

# Design Philosophy

The firmware should remain a small, deterministic and reliable embedded controller.

It should never become responsible for:

* Reading GPU temperatures
* Fan curve calculations
* Cooling policy decisions
* Operating system integration

Those responsibilities belong to the Linux daemon.

The firmware's responsibility is simply:

> "Can I safely run the requested fan speed?"

Everything else belongs above it.
