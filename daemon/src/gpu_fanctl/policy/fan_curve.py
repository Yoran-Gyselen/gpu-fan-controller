from __future__ import annotations

from gpu_fanctl.policy import CurvePoint


class FanCurve:
    def __init__(
        self,
        points: tuple[CurvePoint, ...],
    ) -> None:
        if len(points) < 2:
            raise ValueError("A fan curve requires at least two points.")

        for previous, current in zip(points, points[1:], strict=False):
            if current.temperature <= previous.temperature:
                raise ValueError("Fan curve temperatures must be strictly increasing.")

        for point in points:
            if not 0 <= point.pwm <= 100:
                raise ValueError("PWM must be between 0 and 100.")

        self._points = points

    def interpolate(
        self,
        temperature: int,
    ) -> int:
        if temperature <= self._points[0].temperature:
            return self._points[0].pwm

        if temperature >= self._points[-1].temperature:
            return self._points[-1].pwm

        for lower, upper in zip(self._points, self._points[1:], strict=False):
            if lower.temperature <= temperature <= upper.temperature:
                fraction = (temperature - lower.temperature) / (
                    upper.temperature - lower.temperature
                )

                pwm = lower.pwm + fraction * (upper.pwm - lower.pwm)

                return round(pwm)

        raise RuntimeError("Interpolation failed.")
