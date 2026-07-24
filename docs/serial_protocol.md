# Fan Controller Protocol v1

## Overview

The fan controller communicates with a host system through a serial interface.

The protocol is:

* Text-based
* Line-oriented
* Human-readable
* Request/response based

Each command sent by the host receives exactly one response line from the controller.

## Serial Configuration

| Setting   | Value  |
| --------- | ------ |
| Baud rate | 115200 |
| Data bits | 8      |
| Parity    | None   |
| Stop bits | 1      |

## Message Format

Commands are sent as ASCII text terminated by a newline.

Example:

```
SET PWM 50
```

The controller responds with a single line:

```
OK
```

If a command line exceeds the controller receive buffer, the controller responds with:

```
ERROR BUFFER_OVERFLOW
```

---

# Commands

## PING

### Purpose

Check whether the controller is responding.

### Request

```
PING
```

### Response

```
PONG
```

### Notes

* Does not reset the communication watchdog.
* Intended for diagnostics and connection testing.

---

## HEARTBEAT

### Purpose

Tell the controller that the host is alive.

The host should send this periodically while it expects the fan controller to remain active.

### Request

```
HEARTBEAT
```

### Response

```
OK
```

### Notes

* Resets the communication watchdog.
* Failure to receive heartbeats causes the controller to enter emergency mode.

---

## SET PWM

### Purpose

Set the desired fan PWM duty cycle.

### Request

```
SET PWM <value>
```

Where:

```
0 <= value <= 100
```

Example:

```
SET PWM 50
```

### Response

Success:

```
OK
```

Failure:

```
ERROR INVALID_ARGUMENT
```

or:

```
ERROR OUT_OF_RANGE
```

### Notes

* Resets the communication watchdog.
* The controller applies:

  * startup boost
  * minimum running PWM
  * ramp limiting
  * stall protection

---

# GET Commands

GET commands are read-only and do not reset the communication watchdog.

---

## GET PWM

### Request

```
GET PWM
```

### Response

Example:

```
PWM VALUE=50.0
```

Returns the requested target PWM value.

---

## GET RPM

### Request

```
GET RPM
```

### Response

Example:

```
RPM VALUE=1450
```

Returns the filtered fan speed.

---

## GET STATUS

### Request

```
GET STATUS
```

### Response

Example:

```
STATUS PWM_TARGET=50 PWM_OUTPUT=47 RPM=1450 STATE=RUNNING FAULT=NONE
```

Fields:

| Field      | Description              |
| ---------- | ------------------------ |
| PWM_TARGET | Requested PWM value      |
| PWM_OUTPUT | Actual applied PWM value |
| RPM        | Current fan speed        |
| STATE      | Current controller state |
| FAULT      | Active fault             |

---

## GET VERSION

### Request

```
GET VERSION
```

### Response

Example:

```
VERSION 1.0.0
```

Returns firmware version.

---

## GET INFO

### Request

```
GET INFO
```

### Response

Example:

```
INFO DEVICE=FAN_CONTROLLER MCU=RP2040 FIRMWARE=1.0.0 PROTOCOL=1
```

Returns device information.

---

# Fault Management

## CLEAR FAULTS

### Purpose

Clear an active fault condition.

### Request

```
CLEAR FAULTS
```

### Response

Success:

```
OK
```

### Notes

* Clears the stored fault.
* Does not automatically restart the fan.
* Controller returns to a safe waiting state.
* A new `SET PWM` command is required to start the fan again.

Example:

Before:

```
STATE=FAULT
FAULT=FAN_STALL
```

After:

```
STATE=WAITING_FOR_HOST
FAULT=NONE
```

---

# HELP

## Purpose

List supported commands.

### Request

```
HELP
```

### Response

Example:

```
COMMANDS PING;HEARTBEAT;HELP;SET PWM <0-100>;GET PWM;GET RPM;GET STATUS;GET VERSION;GET INFO;CLEAR FAULTS
```

Commands are separated by semicolons.

---

# Controller States

Possible controller states:

| State            | Meaning                                       |
| ---------------- | --------------------------------------------- |
| BOOTING          | Initial startup                               |
| WAITING_FOR_HOST | Controller initialized and waiting            |
| STARTING         | Fan startup boost active                      |
| RUNNING          | Normal operation                              |
| RECOVERING       | Attempting recovery from stall                |
| EMERGENCY        | Safety mode due to communication loss         |
| FAULT            | Controller stopped due to unrecoverable fault |

---

# Fault Codes

Possible faults:

| Fault                 | Meaning                          |
| --------------------- | -------------------------------- |
| NONE                  | No active fault                  |
| COMMUNICATION_TIMEOUT | Host communication lost          |
| FAN_STALL             | Fan failed to reach expected RPM |

---

# Watchdog Behavior

The controller expects regular communication from the host.

If the communication timeout expires:

1. Controller enters:

```
STATE=EMERGENCY
```

2. Fan output is forced to:

```
PWM_OUTPUT=100
```

3. A new valid communication event restores normal operation.

Commands that reset the watchdog:

* `HEARTBEAT`
* `SET PWM`
* `CLEAR FAULTS`

Commands that do not reset the watchdog:

* `PING`
* `GET PWM`
* `GET RPM`
* `GET STATUS`
* `GET VERSION`
* `GET INFO`
* `HELP`

---

# Protocol Versioning

Current protocol version:

```
1
```

Breaking changes require increasing the protocol version.
