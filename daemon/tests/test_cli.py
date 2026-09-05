from gpu_fanctl.cli import create_parser


def test_parser_uses_expected_program_name():
    parser = create_parser()

    assert parser.prog == "gpu-fanctl"


def test_config_argument():
    parser = create_parser()

    args = parser.parse_args(["--config", "/tmp/config.yaml"])

    assert args.config == "/tmp/config.yaml"


def test_config_defaults_to_none():
    parser = create_parser()

    args = parser.parse_args([])

    assert args.config is None


def test_profile_argument():
    parser = create_parser()
    args = parser.parse_args(["--profile", "performance"])
    assert args.profile == "performance"


def test_profile_defaults_to_none():
    parser = create_parser()
    args = parser.parse_args([])
    assert args.profile is None
