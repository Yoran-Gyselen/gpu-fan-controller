import pytest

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


def test_version_argument(capsys):
    parser = create_parser()

    with pytest.raises(SystemExit) as exc_info:
        parser.parse_args(["--version"])

    assert exc_info.value.code == 0
    assert "gpu-fanctl" in capsys.readouterr().out


def test_help_argument(capsys):
    parser = create_parser()

    with pytest.raises(SystemExit) as exc_info:
        parser.parse_args(["--help"])

    assert exc_info.value.code == 0
    output = capsys.readouterr().out

    assert "usage:" in output
    assert "--config" in output
    assert "--profile" in output
    assert "--version" in output


def test_invalid_profile_is_rejected():
    parser = create_parser()

    with pytest.raises(SystemExit) as exc_info:
        parser.parse_args(["--profile", "invalid"])

    assert exc_info.value.code == 2
