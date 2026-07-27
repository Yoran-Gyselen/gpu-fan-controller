from __future__ import annotations

import logging
from threading import Event

from gpu_fanctl.config import Config

logger = logging.getLogger(__name__)


class FanDaemon:
    def __init__(self, config: Config) -> None:
        self.config = config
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

        logger.info(
            "Update interval: %ss",
            self.config.policy.update_interval,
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
        logger.debug("Running daemon update cycle")

    def stop(self) -> None:
        if not self._running:
            return

        logger.info("Stopping GPU fan daemon")

        self.shutdown_event.set()
        self._running = False
