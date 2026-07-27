from gpu_fanctl.policy import CurvePolicy


def test_curve_policy(fan_curve, gpu_state):
    policy = CurvePolicy(fan_curve)

    command = policy.calculate(gpu_state)

    assert command.pwm == 58
