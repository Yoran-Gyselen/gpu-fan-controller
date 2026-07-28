from __future__ import annotations

import logging
from threading import Event

from gpu_fanctl.config import Config
from gpu_fanctl.gpu import GPUMonitor
from gpu_fanctl.policy import FanPolicy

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
    ) -> None:
        self.config = config
        self.gpu_monitor = gpu_monitor
        self.policy = policy

        self.shutdown_event = Event()
        self._running = False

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
            self.stop()

    def update(self) -> None:
        gpu = self.gpu_monitor.read()

        command = self.policy.calculate(gpu)

        logger.info(
            ("GPU=%s°C Utilization=%s%% Target PWM=%s%%"),
            gpu.temperature,
            gpu.utilization,
            command.pwm,
        )

    def stop(self) -> None:
        if not self._running:
            return

        logger.info("Stopping GPU fan daemon")

        self.gpu_monitor.close()

        self.shutdown_event.set()
        self._running = False
