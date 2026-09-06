# GPU Fan Controller Daemon

`gpu-fanctl` is a Linux daemon for automatically controlling an external PWM fan based on NVIDIA GPU telemetry.

It is designed to work with the RP2040-based fan controller included in this repository and was initially developed for cooling an NVIDIA Tesla P40.

## Architecture

The daemon periodically reads GPU telemetry through NVIDIA Management Library (NVML), determines the appropriate fan speed using a configurable fan curve, and sends the resulting PWM command to the RP2040 fan controller over a serial connection.

```text
NVIDIA GPU
    │
    ▼
NVML Monitor
    │
    ▼
Fan Policy
    │
    ▼
Fan Controller
    │
    ▼
Serial Protocol
    │
    ▼
RP2040 Fan Controller
    │
    ▼
PWM Fan
```

The daemon is responsible for:

* Reading GPU temperature and other telemetry.
* Calculating the desired fan speed using configurable fan curves.
* Applying temperature hysteresis and PWM thresholds.
* Communicating with the RP2040 fan controller.
* Detecting controller communication failures.
* Reconnecting after communication failures.
* Applying a 100% PWM failsafe when necessary.
* Handling clean startup and shutdown.
* Responding to `SIGINT` and `SIGTERM`.

The RP2040 firmware provides an additional hardware-side communication watchdog. If communication with the daemon is lost, the controller independently switches the fan to its emergency behavior.

## Requirements

* Linux
* Python 3.12 or newer
* NVIDIA GPU with a working NVIDIA driver
* NVIDIA Management Library (NVML)
* RP2040-based fan controller
* PWM-compatible fan
* Serial connection between the host and fan controller

## Installation

The daemon is packaged as a standard Python project.

Development dependencies are managed with [`uv`](https://docs.astral.sh/uv/).

Install the project and its dependencies in a virtual environment with:

```bash
uv sync
```

The command-line application can then be invoked with:

```bash
uv run gpu-fanctl
```

For production deployment, the package can be installed into a system Python environment or a dedicated virtual environment. The recommended `systemd` deployment is documented separately.

## Configuration

The default configuration is located at:

```text
config/default.yaml
```

A different configuration file can be selected with:

```bash
gpu-fanctl --config /path/to/config.yaml
```

The configuration contains:

* Serial controller settings.
* Active fan profile.
* Policy settings.
* Fan curves for the available profiles.

The available profiles are:

* `silent`
* `balanced`
* `performance`

The active profile can also be overridden for a single invocation:

```bash
gpu-fanctl --profile performance
```

This does not modify the configuration file.

## Command-line usage

Start the daemon using the default configuration:

```bash
gpu-fanctl
```

Use a custom configuration:

```bash
gpu-fanctl --config /path/to/config.yaml
```

Override the configured fan profile:

```bash
gpu-fanctl --profile performance
```

Use both options together:

```bash
gpu-fanctl --config /path/to/config.yaml --profile performance
```

Display the version:

```bash
gpu-fanctl --version
```

Display available options:

```bash
gpu-fanctl --help
```

## Development

Install the development environment:

```bash
uv sync
```

Run the test suite:

```bash
uv run pytest
```

Run formatting and linting:

```bash
uv run ruff format .
uv run ruff check --fix .
```

Run static type checking:

```bash
uv run mypy src
```

The complete project check can be run with:

```bash
uv run ruff format .
uv run ruff check --fix .
uv run mypy src
uv run pytest
```

## Project structure

```text
daemon/
├── config/
│   └── default.yaml
├── src/
│   └── gpu_fanctl/
│       ├── cli.py
│       ├── config/
│       ├── controller/
│       ├── daemon.py
│       ├── exceptions.py
│       ├── gpu/
│       ├── logging.py
│       ├── main.py
│       ├── policy/
│       └── version.py
├── systemd/
│   └── gpu-fanctl.service
├── tests/
├── pyproject.toml
└── uv.lock
```

## Safety

The daemon is designed to fail toward increased cooling rather than reduced cooling.

When a serious communication or runtime failure occurs, the daemon attempts to command 100% fan speed. The RP2040 fan controller also has its own communication watchdog and can independently enter its emergency state when host communication is lost.

Clean shutdown likewise attempts to set the fan to 100% before the controller connection is closed.

## Related components

The daemon is part of the larger GPU Fan Controller project.

* The repository root README provides an overview of the complete project.
* The `firmware/` directory contains the RP2040 fan controller firmware and its documentation.
* The `systemd/` directory contains the service definition used for Linux deployment.

## License

This project is licensed under the MIT License.
