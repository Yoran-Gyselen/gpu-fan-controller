# Fan Controller Firmware

Firmware for the RP2040-based fan controller used to control and monitor a PWM-controlled fan.

The controller provides:

* PWM fan speed control
* RPM monitoring through tachometer feedback
* Startup boost
* Minimum running PWM protection
* PWM ramp limiting
* Fan stall detection and recovery
* Communication watchdog with emergency fan mode
* Serial command interface for host control

The firmware runs on a Raspberry Pi RP2040 microcontroller and communicates with a host system over USB serial.

---

## Hardware

### Microcontroller

* Raspberry Pi RP2040
* Tested with: Tenstar RP2040 Zero

### Fan

Designed for a 4-pin PWM fan:

* 12V power
* GND
* Tachometer signal
* PWM control signal

Example:

| Fan wire | Function      |
| -------- | ------------- |
| 12V      | Fan power     |
| GND      | Fan ground    |
| Tach     | RPM feedback  |
| PWM      | Speed control |

---

## Pin Configuration

Current pin mapping:

| RP2040 Pin | Function       |
| ---------- | -------------- |
| GPIO2      | Fan PWM        |
| GPIO3      | Fan tachometer |

The pin configuration can be changed in:

```text
src/config.h
```

---

## Software Requirements

### Development environment

* Visual Studio Code
* PlatformIO extension

### Platform

The firmware is built using:

* Arduino framework
* RP2040 PlatformIO platform

---

## Building

Open the `firmware` directory in VS Code with PlatformIO installed.

Build:

```bash
pio run
```

A successful build should complete without errors.

---

## Uploading

Connect the RP2040 board through USB.

Upload:

```bash
pio run --target upload
```

If the board is not detected automatically:

1. Hold the BOOT button.
2. Connect USB.
3. Release the BOOT button.
4. Upload again.

---

## Serial Interface

The controller communicates through USB serial.

Configuration:

| Setting   | Value  |
| --------- | ------ |
| Baud rate | 115200 |
| Data bits | 8      |
| Parity    | None   |
| Stop bits | 1      |

Example:

```text
SET PWM 50
```

Response:

```text
OK
```

If a command line exceeds the receive buffer, the controller responds with:

```text
ERROR BUFFER_OVERFLOW
```

The complete command specification is documented in:

```text
../docs/serial_protocol.md
```

---

## Project Structure

```
firmware/
│
├── src/
│   ├── main.cpp
│   ├── fan_controller.cpp
│   ├── command_parser.cpp
│   ├── serial_manager.cpp
│   ├── tachometer.cpp
│   ├── pwm_driver.cpp
│   └── communication_monitor.cpp
│
├── include/
│
├── platformio.ini
└── README.md
```

---

## Firmware Architecture

The firmware is divided into several components:

### FanController

Responsible for:

* fan state machine
* PWM control logic
* safety handling
* fault management

### Tachometer

Responsible for:

* RPM measurement
* pulse counting
* RPM filtering

### PwmDriver

Responsible for:

* generating PWM output

### CommunicationMonitor

Responsible for:

* host communication timeout detection
* emergency mode triggering

### CommandParser

Responsible for:

* parsing serial commands
* executing protocol actions

---

## Controller States

The controller can be in one of the following states:

| State            | Description                       |
| ---------------- | --------------------------------- |
| BOOTING          | Initial startup                   |
| WAITING_FOR_HOST | Waiting for host communication    |
| STARTING         | Startup boost active              |
| RUNNING          | Normal operation                  |
| RECOVERING       | Attempting fan recovery           |
| EMERGENCY        | Communication timeout safety mode |
| FAULT            | Unrecoverable fault               |

---

## Configuration

Runtime constants are stored in:

```text
src/config.h
```

Examples:

* PWM pins
* tachometer settings
* communication timeout
* RPM filtering
* startup boost duration
* ramp rates
* stall detection thresholds

---

## Debugging

Useful commands:

Check status:

```text
GET STATUS
```

Example:

```text
STATUS PWM_TARGET=50 PWM_OUTPUT=50 RPM=1400 STATE=RUNNING FAULT=NONE
```

Test communication:

```text
PING
```

Keep the controller alive:

```text
HEARTBEAT
```

Set fan speed:

```text
SET PWM 50
```

---

## Versioning

Firmware versions follow semantic versioning:

```
MAJOR.MINOR.PATCH
```

Current firmware version:

```
1.0.0
```

The serial protocol version is tracked separately.

---

## License

See the repository root for license information.
