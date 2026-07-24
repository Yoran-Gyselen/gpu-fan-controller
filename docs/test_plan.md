# Firmware Test Plan

## RP2040 GPU Cooling Fan Controller Firmware

This document defines the validation procedure for the RP2040 fan controller firmware.

The purpose of this test plan is to verify that the firmware:

* Correctly controls the PWM fan
* Reports accurate RPM information
* Handles communication correctly
* Recovers safely from faults
* Fails into a safe cooling state when required

A release should only be made after all applicable tests have passed.

---

# Test Environment

## Hardware

* [ ] Tenstar RP2040 Zero
* [ ] Arctic P12 Pro PST fan
* [ ] 12V fan power supply
* [ ] USB serial connection
* [ ] Host computer with serial terminal

## Software

* [ ] Latest firmware build
* [ ] Serial terminal configured:

  * Baud rate: 115200
  * Data bits: 8
  * Parity: None
  * Stop bits: 1

---

# 1. Boot and Initialization

## 1.1 Cold Boot

### Procedure

1. Disconnect USB power.
2. Wait several seconds.
3. Reconnect USB power.
4. Open serial terminal.

### Expected Result

* [ ] Firmware starts without errors.
* [ ] Serial communication works.
* [ ] No unexpected debug messages appear.
* [ ] Controller enters a valid initial state.

---

## 1.2 Initial Status

Command:

```
GET STATUS
```

Verify:

* [ ] Response is received.
* [ ] State is valid.
* [ ] Fault is `NONE`.

---

# 2. Serial Protocol Validation

## 2.1 Valid Commands

Test:

```
PING
```

Expected:

```
PONG
```

* [ ] Pass

```
HEARTBEAT
```

Expected:

```
OK
```

* [ ] Pass

```
HELP
```

* [ ] Pass

```
GET PWM
```

* [ ] Pass

```
GET RPM
```

* [ ] Pass

```
GET STATUS
```

* [ ] Pass

```
GET INFO
```

* [ ] Pass

```
GET VERSION
```

* [ ] Pass

```
CLEAR FAULTS
```

* [ ] Pass

---

## 2.2 PWM Commands

Test:

```
SET PWM 0
```

* [ ] Accepted

```
SET PWM 20
```

* [ ] Accepted

```
SET PWM 50
```

* [ ] Accepted

```
SET PWM 100
```

* [ ] Accepted

---

## 2.3 Invalid Commands

Test:

```
ABC
```

Expected:

```
ERROR UNKNOWN_COMMAND
```

* [ ] Pass

```
SET
```

Expected:

```
ERROR INVALID_ARGUMENT
```

* [ ] Pass

```
SET PWM
```

Expected:

```
ERROR INVALID_ARGUMENT
```

* [ ] Pass

```
SET PWM TEST
```

Expected:

```
ERROR INVALID_ARGUMENT
```

* [ ] Pass

```
SET PWM -1
```

Expected:

```
ERROR OUT_OF_RANGE
```

* [ ] Pass

```
SET PWM 101
```

Expected:

```
ERROR OUT_OF_RANGE
```

* [ ] Pass

---

## 2.4 Buffer Overflow Protection

### Procedure

Send a command longer than the configured serial buffer.

Expected:

```
ERROR BUFFER_OVERFLOW
```

Verify:

* [ ] Overflow is detected.
* [ ] Firmware continues operating normally.
* [ ] Subsequent commands still work.

---

# 3. PWM Control

## 3.1 Fan Off

Command:

```
SET PWM 0
```

Verify:

* [ ] Fan stops.
* [ ] PWM output becomes 0%.
* [ ] No startup boost occurs.

---

## 3.2 Startup Boost

Command:

```
SET PWM 20
```

Verify:

* [ ] Output immediately increases to startup PWM.
* [ ] Startup boost duration is correct.
* [ ] Output returns to requested PWM afterwards.

---

## 3.3 Minimum Running PWM

Command:

```
SET PWM 10
```

Verify:

* [ ] Target remains 10%.
* [ ] Output is raised to minimum running PWM.
* [ ] Fan remains stable.

---

## 3.4 Ramp Up

Procedure:

```
SET PWM 20
```

then:

```
SET PWM 80
```

Verify:

* [ ] Output increases gradually.
* [ ] No sudden PWM jump occurs.
* [ ] Ramp-up limit works correctly.

---

## 3.5 Ramp Down

Procedure:

```
SET PWM 80
```

then:

```
SET PWM 20
```

Verify:

* [ ] Output decreases gradually.
* [ ] Ramp-down limit works correctly.

---

## 3.6 Immediate Fan Stop

While running:

```
SET PWM 0
```

Verify:

* [ ] Fan stops immediately.
* [ ] Ramp limiting does not delay shutdown.
* [ ] Next startup still works correctly.

---

# 4. RPM Monitoring

## 4.1 Normal RPM Reading

Run:

```
SET PWM 50
```

Verify:

```
GET RPM
```

* [ ] RPM value is non-zero.
* [ ] RPM is stable.
* [ ] RPM changes when PWM changes.

---

## 4.2 Zero RPM Detection

Stop the fan manually.

Verify:

* [ ] RPM eventually reaches 0.
* [ ] Controller detects stopped fan.

---

# 5. Communication Safety

## 5.1 Communication Timeout

Procedure:

1. Set fan speed:

```
SET PWM 50
```

2. Stop sending commands.
3. Wait longer than communication timeout.

Expected:

```
STATE=EMERGENCY
FAULT=COMMUNICATION_TIMEOUT
PWM_OUTPUT=100
```

Verify:

* [ ] Timeout is detected.
* [ ] Fan goes to maximum cooling.
* [ ] Fault is reported.

---

## 5.2 Communication Recovery

After timeout:

Send:

```
HEARTBEAT
```

Verify:

* [ ] Emergency state clears.
* [ ] Fan restarts if target PWM requires it.
* [ ] Fan remains off if target PWM is zero.

---

# 6. Stall Detection

## 6.1 Successful Recovery

Procedure:

1. Run:

```
SET PWM 50
```

2. Block fan briefly.
3. Release fan.

Verify:

State transition:

```
RUNNING
    ↓
RECOVERING
    ↓
RUNNING
```

* [ ] Recovery succeeds.

---

## 6.2 Failed Recovery

Procedure:

1. Run:

```
SET PWM 50
```

2. Block fan continuously.

Verify:

State transition:

```
RUNNING
    ↓
RECOVERING
    ↓
FAULT
```

Verify:

* [ ] Fault is reported.
* [ ] Fan continues safe behavior.
* [ ] Fault can be cleared.

---

## 6.3 Clear Faults

Command:

```
CLEAR FAULTS
```

Verify:

* [ ] Fault clears.
* [ ] Controller returns to normal operation.

---

# 7. Long-Term Stability Test

Recommended duration:

Minimum:

* 1 hour

Preferred:

* Overnight

Procedure:

Run different speeds:

```
SET PWM 20
```

wait

```
SET PWM 50
```

wait

```
SET PWM 100
```

Verify:

* [ ] No firmware crashes.
* [ ] No unexpected resets.
* [ ] No communication failures.
* [ ] RPM remains stable.
* [ ] No memory-related issues.

---

# 8. Release Checklist

Before releasing a firmware version:

## Code

* [ ] Firmware builds successfully.
* [ ] No compiler warnings.
* [ ] No debug prints remain.
* [ ] No unused code remains.
* [ ] No TODO/FIXME items remain.

## Documentation

* [ ] README is updated.
* [ ] Serial protocol documentation matches implementation.
* [ ] Changelog is updated.
* [ ] Test plan completed.

## Repository

* [ ] Git working tree is clean.
* [ ] Firmware version updated.
* [ ] Release tag created.

Example:

```
v1.0.0
```

---

# Test Result

Firmware version:

```
________________
```

Date:

```
________________
```

Tester:

```
________________
```

Result:

* [ ] PASS
* [ ] FAIL

Notes:

```
________________________________

________________________________
```
