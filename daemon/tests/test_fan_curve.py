import pytest

from gpu_fanctl.policy import CurvePoint
from gpu_fanctl.policy.fan_curve import FanCurve


def test_fan_curve_interpolation() -> None:
    curve = FanCurve(
        (
            CurvePoint(30, 20),
            CurvePoint(40, 30),
            CurvePoint(50, 45),
            CurvePoint(60, 70),
            CurvePoint(75, 100),
        )
    )

    # Below minimum
    assert curve.interpolate(10) == 20

    # Above maximum
    assert curve.interpolate(100) == 100

    # Exact points
    assert curve.interpolate(30) == 20
    assert curve.interpolate(40) == 30
    assert curve.interpolate(50) == 45

    # Midpoints
    assert curve.interpolate(35) == 25
    assert curve.interpolate(55) == 58

    # Near the end
    assert curve.interpolate(70) == 90

    # At the maximum
    assert curve.interpolate(75) == 100


def test_fan_curve_requires_at_least_two_points() -> None:
    with pytest.raises(
        ValueError,
        match="at least two points",
    ):
        FanCurve((CurvePoint(30, 20),))


def test_fan_curve_requires_increasing_temperatures() -> None:
    with pytest.raises(
        ValueError,
        match="strictly increasing",
    ):
        FanCurve(
            (
                CurvePoint(30, 20),
                CurvePoint(30, 40),
            )
        )

    with pytest.raises(
        ValueError,
        match="strictly increasing",
    ):
        FanCurve(
            (
                CurvePoint(40, 20),
                CurvePoint(30, 40),
            )
        )


def test_fan_curve_requires_valid_pwm() -> None:
    with pytest.raises(
        ValueError,
        match="between 0 and 100",
    ):
        FanCurve(
            (
                CurvePoint(30, -1),
                CurvePoint(40, 50),
            )
        )

    with pytest.raises(
        ValueError,
        match="between 0 and 100",
    ):
        FanCurve(
            (
                CurvePoint(30, 20),
                CurvePoint(40, 101),
            )
        )
