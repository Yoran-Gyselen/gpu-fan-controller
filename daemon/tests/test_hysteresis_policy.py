from datetime import datetime

import pytest

from gpu_fanctl.gpu import GPUState
from gpu_fanctl.policy import (
    CurvePoint,
    CurvePolicy,
    FanCurve,
    HysteresisPolicy,
)


def make_gpu_state(temperature: int) -> GPUState:
    return GPUState(
        temperature=temperature,
        utilization=75,
        power=140.0,
        memory_used=8_000_000_000,
        timestamp=datetime.now(),
    )


def make_policy(hysteresis: int = 2) -> HysteresisPolicy:
    curve = FanCurve(
        (
            CurvePoint(30, 20),
            CurvePoint(40, 30),
            CurvePoint(50, 45),
            CurvePoint(60, 70),
            CurvePoint(75, 100),
        )
    )

    return HysteresisPolicy(
        policy=CurvePolicy(curve),
        temperature_hysteresis=hysteresis,
    )


def test_first_calculation_is_always_accepted() -> None:
    policy = make_policy()

    command = policy.calculate(make_gpu_state(55))

    assert command.pwm == 58


def test_temperature_change_below_hysteresis_keeps_previous_command() -> None:
    policy = make_policy(hysteresis=2)

    first = policy.calculate(make_gpu_state(55))
    second = policy.calculate(make_gpu_state(56))

    assert first.pwm == 58
    assert second.pwm == 58


def test_temperature_change_at_hysteresis_boundary_is_accepted() -> None:
    policy = make_policy(hysteresis=2)

    policy.calculate(make_gpu_state(55))
    command = policy.calculate(make_gpu_state(57))

    assert command.pwm == 62


def test_temperature_decrease_at_hysteresis_boundary_is_accepted() -> None:
    policy = make_policy(hysteresis=2)

    policy.calculate(make_gpu_state(57))
    command = policy.calculate(make_gpu_state(55))

    assert command.pwm == 58


def test_rejected_temperature_change_does_not_move_reference_temperature() -> None:
    policy = make_policy(hysteresis=2)

    policy.calculate(make_gpu_state(55))

    # 56°C is below the 2°C threshold and is rejected.
    policy.calculate(make_gpu_state(56))

    # The reference should still be 55°C, so 57°C must be accepted.
    command = policy.calculate(make_gpu_state(57))

    assert command.pwm == 62


def test_zero_hysteresis_accepts_temperature_changes() -> None:
    policy = make_policy(hysteresis=0)

    policy.calculate(make_gpu_state(55))
    command = policy.calculate(make_gpu_state(56))

    assert command.pwm == 60


def test_negative_hysteresis_is_rejected() -> None:
    curve = FanCurve(
        (
            CurvePoint(30, 20),
            CurvePoint(40, 30),
        )
    )

    base_policy = CurvePolicy(curve)

    with pytest.raises(
        ValueError,
        match="Temperature hysteresis must not be negative",
    ):
        HysteresisPolicy(
            policy=base_policy,
            temperature_hysteresis=-1,
        )
