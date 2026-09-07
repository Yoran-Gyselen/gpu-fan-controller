from __future__ import annotations

from typing import TYPE_CHECKING

from .base import FanPolicy
from .curve import CurvePolicy
from .fan_curve import FanCurve
from .hysteresis import HysteresisPolicy

if TYPE_CHECKING:
    from gpu_fanctl.config.models import Config


def create_policy(config: Config) -> FanPolicy:
    """Create the configured fan policy."""
    profile = config.profiles[config.policy.profile]
    curve = FanCurve(profile.curve)

    return HysteresisPolicy(
        policy=CurvePolicy(curve),
        temperature_hysteresis=config.policy.temperature_hysteresis,
    )
