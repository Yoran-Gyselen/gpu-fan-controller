from dataclasses import replace

from gpu_fanctl.daemon import FanDaemon
from gpu_fanctl.policy import CurvePolicy, HysteresisPolicy


def test_daemon_creation(
    config,
    fake_monitor,
    fake_policy,
    fake_controller,
):
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=fake_policy,
        controller=fake_controller,
    )

    assert not daemon.running


def test_daemon_applies_hysteresis_and_pwm_threshold(
    config,
    gpu_state,
    fan_curve,
    fake_monitor,
    fake_controller,
):
    policy = HysteresisPolicy(
        policy=CurvePolicy(fan_curve),
        temperature_hysteresis=config.policy.temperature_hysteresis,
    )
    daemon = FanDaemon(
        config=config,
        gpu_monitor=fake_monitor,
        policy=policy,
        controller=fake_controller,
    )

    daemon.update()
    assert len(fake_controller.commands) == 1
    first_command = fake_controller.commands[-1]

    fake_monitor._state = replace(
        gpu_state,
        temperature=gpu_state.temperature + 1,
    )
    daemon.update()

    assert len(fake_controller.commands) == 1
    assert fake_controller.commands[-1] == first_command
