from __future__ import annotations

import logging
import time
from threading import Event

from gpu_fanctl.config import Config
from gpu_fanctl.controller.base import FanController
from gpu_fanctl.exceptions import ControllerCommunicationError, GPUMonitorError
from gpu_fanctl.gpu import GPUMonitor
from gpu_fanctl.policy import FanPolicy
from gpu_fanctl.policy.models import FanCommand

logger = logging.getLogger(__name__)


class FanDaemon:
    """
    Main application daemon.
    """

    RECOVERY_DELAYS = (1.0, 2.0, 5.0, 10.0, 30.0)

    def __init__(
        self,
        config: Config,
        gpu_monitor: GPUMonitor,
        policy: FanPolicy,
        controller: FanController,
    ) -> None:
        self.config = config
        self.gpu_monitor = gpu_monitor
        self.policy = policy
        self.controller = controller

        self.shutdown_event = Event()
        self._running = False
        self.last_pwm: int | None = None

        self._recovery_attempt = 0
        self._next_reconnect: float | None = None

    @property
    def running(self) -> bool:
        return self._running

    @property
    def recovering(self) -> bool:
        return self._next_reconnect is not None

    def start(self) -> None:
        if self._running:
            logger.warning("Daemon already running")
            return

        logger.info("Starting GPU fan daemon")

        logger.info(
            "Active profile: %s",
            self.config.policy.profile.value,
        )

        self._running = True

    def run(self) -> None:
        self.start()

        try:
            while not self.shutdown_event.is_set():
                if self.recovering:
                    self._run_recovery_cycle()
                else:
                    self.update()

                if self.recovering:
                    continue

                self.shutdown_event.wait(
                    timeout=self.config.policy.update_interval,
                )

        finally:
            if self._running:
                self.stop()

    def update(self) -> None:
        try:
            gpu = self.gpu_monitor.read()
        except GPUMonitorError:
            logger.exception("Failed to read GPU telemetry")

            try:
                self.controller.apply(FanCommand(pwm=100))
            except ControllerCommunicationError:
                logger.exception("Failed to activate 100%% fan failsafe after GPU monitor failure")
                self._enter_recovery()

            return

        command = self.policy.calculate(gpu)

        try:
            if self.should_update_pwm(command):
                self.controller.apply(command)
                self.last_pwm = command.pwm

            self.controller.heartbeat()

            status = self.controller.get_status()

        except ControllerCommunicationError as exc:
            logger.error(
                "Fan controller communication failed: %s",
                exc,
            )

            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(
                    "Fan controller communication failure details",
                    exc_info=True,
                )

            self._enter_recovery()
            return

        logger.debug(
            "GPU temp=%s°C | PWM target=%s%% | PWM output=%s%% | RPM=%s | state=%s | fault=%s",
            gpu.temperature,
            status.pwm_target,
            status.pwm_output,
            status.rpm,
            status.state,
            status.fault,
        )

    def should_update_pwm(
        self,
        command: FanCommand,
    ) -> bool:
        if self.last_pwm is None:
            return True

        threshold = self.config.policy.pwm_threshold

        return abs(command.pwm - self.last_pwm) >= threshold

    def _enter_recovery(self) -> None:
        if self.recovering:
            return

        delay = self.RECOVERY_DELAYS[0]

        self._recovery_attempt = 0
        self._next_reconnect = time.monotonic() + delay

        logger.warning(
            "Fan controller communication lost; next reconnect attempt in %.1f seconds",
            delay,
        )

    def _run_recovery_cycle(self) -> None:
        if self._next_reconnect is None:
            return

        remaining = self._next_reconnect - time.monotonic()

        if remaining > 0:
            self.shutdown_event.wait(timeout=remaining)
            return

        try:
            self.controller.reconnect()
        except ControllerCommunicationError as exc:
            self._recovery_attempt += 1

            delay = self.RECOVERY_DELAYS[
                min(
                    self._recovery_attempt,
                    len(self.RECOVERY_DELAYS) - 1,
                )
            ]

            self._next_reconnect = time.monotonic() + delay

            logger.warning(
                "Fan controller reconnect failed: %s; next attempt in %.1f seconds",
                exc,
                delay,
            )

            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(
                    "Fan controller reconnect failure details",
                    exc_info=True,
                )

            return

        logger.info("Fan controller connection recovered")

        self._recovery_attempt = 0
        self._next_reconnect = None

    def stop(self) -> None:
        if not self._running:
            return

        logger.info("Stopping GPU fan daemon")

        try:
            self.controller.apply(FanCommand(pwm=100))
        except ControllerCommunicationError as exc:
            logger.warning(
                "Fan controller unavailable during shutdown: %s",
                exc,
            )

            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(
                    "Fan shutdown communication failure details",
                    exc_info=True,
                )

        try:
            self.controller.close()
        except ControllerCommunicationError:
            logger.exception("Failed to close fan controller during shutdown")

        try:
            self.gpu_monitor.close()
        except Exception:
            logger.exception("Failed to close GPU monitor during shutdown")

        self.shutdown_event.set()
        self._running = False

    def request_shutdown(self) -> None:
        logger.info("Shutdown requested")
        self.shutdown_event.set()
