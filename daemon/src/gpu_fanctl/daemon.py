from __future__ import annotations

import logging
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

    @property
    def running(self) -> bool:
        return self._running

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
                self.update()

                self.shutdown_event.wait(timeout=self.config.policy.update_interval)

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

            return

        command = self.policy.calculate(gpu)

        if self.should_update_pwm(command):
            self.controller.apply(command)
            self.last_pwm = command.pwm

        self.controller.heartbeat()

        status = self.controller.get_status()

        logger.info(
            "Target PWM=%s%% RPM=%s STATE=%s",
            command.pwm,
            status.rpm,
            status.state,
        )

    def should_update_pwm(
        self,
        command: FanCommand,
    ) -> bool:

        if self.last_pwm is None:
            return True

        threshold = self.config.policy.pwm_threshold

        return abs(command.pwm - self.last_pwm) >= threshold

    def stop(self) -> None:
        if not self._running:
            return

        logger.info("Stopping GPU fan daemon")

        self.controller.close()
        self.gpu_monitor.close()

        self.shutdown_event.set()
        self._running = False
