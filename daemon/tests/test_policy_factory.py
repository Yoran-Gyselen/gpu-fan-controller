from gpu_fanctl.policy import (
    CurvePolicy,
    HysteresisPolicy,
    create_policy,
)


def test_create_policy_uses_configured_profile(config):
    policy = create_policy(config)

    assert isinstance(policy, HysteresisPolicy)
    assert isinstance(policy._policy, CurvePolicy)


def test_create_policy_uses_configured_hysteresis(config):
    policy = create_policy(config)

    assert policy._temperature_hysteresis == config.policy.temperature_hysteresis
