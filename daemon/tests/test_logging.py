import logging

import pytest

from gpu_fanctl.logging import setup_logging


def test_logging_setup_defaults_to_info():
    setup_logging()

    assert logging.getLogger().level == logging.INFO


def test_logging_setup_accepts_string_level():
    setup_logging("DEBUG")

    assert logging.getLogger().level == logging.DEBUG


def test_logging_setup_accepts_lowercase_string_level():
    setup_logging("debug")

    assert logging.getLogger().level == logging.DEBUG


def test_logging_setup_rejects_invalid_level() -> None:
    with pytest.raises(ValueError, match="Invalid logging level"):
        setup_logging("TRACE")
