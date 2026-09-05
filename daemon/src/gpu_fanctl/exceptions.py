class ConfigurationError(Exception):
    """Configuration is invalid."""


class GPUMonitorError(Exception):
    """Unable to read GPU telemetry."""


class ControllerCommunicationError(Exception):
    """Communication with the fan controller failed."""


class ProtocolError(Exception):
    """Received an invalid protocol response."""
