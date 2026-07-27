import logging

from gpu_fanctl.gpu import NVMLMonitor
from gpu_fanctl.logging import setup_logging

logger = logging.getLogger(__name__)

setup_logging()


monitor = NVMLMonitor()

state = monitor.read()

logger.info(
    "GPU temperature: %s°C",
    state.temperature,
)

logger.info(
    "GPU utilization: %s%%",
    state.utilization,
)

monitor.close()
