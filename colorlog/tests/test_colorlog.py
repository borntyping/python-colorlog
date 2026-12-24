"""Test the colorlog.colorlog module."""

import logging
import sys
import unittest.mock

import pytest

import colorlog


def test_colored_formatter(create_and_test_logger):
    create_and_test_logger()


def test_custom_colors(create_and_test_logger):
    """Disable all colors and check no escape codes are output."""
    create_and_test_logger(
        log_colors={}, reset=False, validator=lambda line: "\x1b[" not in line
    )


def test_reset(create_and_test_logger):
    create_and_test_logger(reset=True, validator=lambda line: line.endswith("\x1b[0m"))


def test_no_reset(create_and_test_logger):
    create_and_test_logger(
        fmt="%(reset)s%(log_color)s%(levelname)s:%(name)s:%(message)s",
        reset=False,
        # Check that each line does not end with an escape code
        validator=lambda line: not line.endswith("\x1b[0m"),
    )


def test_secondary_colors(create_and_test_logger):
    expected = ":\x1b[31mtest_secondary_colors:\x1b[34m"
    create_and_test_logger(
        fmt=(
            "%(log_color)s%(levelname)s:"
            "%(name_log_color)s%(name)s:"
            "%(message_log_color)s%(message)s"
        ),
        secondary_log_colors={
            "name": {
                "DEBUG": "red",
                "INFO": "red",
                "WARNING": "red",
                "ERROR": "red",
                "CRITICAL": "red",
            },
            "message": {
                "DEBUG": "blue",
                "INFO": "blue",
                "WARNING": "blue",
                "ERROR": "blue",
                "CRITICAL": "blue",
            },
        },
        validator=lambda line: expected in line,
    )


def test_some_secondary_colors(create_and_test_logger):
    lines = create_and_test_logger(
        fmt="%(message_log_color)s%(message)s",
        secondary_log_colors={"message": {"ERROR": "red", "CRITICAL": "red"}},
    )
    # Check that only two lines are colored
    assert len([line for line in lines if "\x1b[31m" in line]) == 2


def test_percent_style(create_and_test_logger):
    create_and_test_logger(
        fmt="%(log_color)s%(levelname)s%(reset)s:%(name)s:%(message)s", style="%"
    )


def test_braces_style(create_and_test_logger):
    create_and_test_logger(
        fmt="{log_color}{levelname}{reset}:{name}:{message}", style="{"
    )


def test_template_style(create_and_test_logger):
    create_and_test_logger(
        fmt="${log_color}${levelname}${reset}:${name}:${message}", style="$"
    )


class TestLevelFormatter:
    def test_level_formatter(self, create_and_test_logger):
        create_and_test_logger(
            formatter_class=colorlog.LevelFormatter,
            fmt={
                "DEBUG": "%(message)s",
                "INFO": "%(message)s",
                "WARNING": "%(message)s",
                "ERROR": "%(message)s",
                "CRITICAL": "%(message)s",
            },
        )

    def test_unlisted_level_uses_default(self):
        """A level missing from fmt must not raise; it uses the fallback."""
        logging.addLevelName(25, "NOTICE")
        formatter = colorlog.LevelFormatter(fmt={"INFO": "%(message)s"})
        record = logging.LogRecord(
            "test", 25, "path", 1, "a notice message", None, None
        )
        assert "a notice message" in formatter.format(record)

    def test_explicit_default_key(self):
        """A 'DEFAULT' entry overrides the fallback format for unlisted levels."""
        logging.addLevelName(25, "NOTICE")
        formatter = colorlog.LevelFormatter(
            fmt={
                "INFO": "%(message)s",
                "DEFAULT": "DEFAULT: %(message)s",
            }
        )
        record = logging.LogRecord(
            "test", 25, "path", 1, "a notice message", None, None
        )
        assert "DEFAULT: a notice message" in formatter.format(record)


def test_ttycolorlog(create_and_test_logger, monkeypatch):
    monkeypatch.setattr(sys.stderr, "isatty", lambda: True)
    create_and_test_logger(
        formatter_class=colorlog.TTYColoredFormatter,
        validator=lambda line: "\x1b[" in line,
        stream=sys.stderr,
    )


def test_ttycolorlog_notty(create_and_test_logger, monkeypatch):
    monkeypatch.setattr(sys.stderr, "isatty", lambda: False)
    create_and_test_logger(
        formatter_class=colorlog.TTYColoredFormatter,
        validator=lambda line: "\x1b[" not in line,
        stream=sys.stderr,
    )


def test_no_color_env(create_and_test_logger, monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    create_and_test_logger(validator=lambda line: "\x1b[" not in line)


def test_no_color_env_empty(create_and_test_logger, monkeypatch):
    """An empty NO_COLOR is the same as an unset one."""
    monkeypatch.setenv("NO_COLOR", "")
    create_and_test_logger(validator=lambda line: "\x1b[" in line)


def test_force_color_env(create_and_test_logger, monkeypatch):
    monkeypatch.setenv("FORCE_COLOR", "1")
    create_and_test_logger(no_color=True, validator=lambda line: "\x1b[" in line)


def test_force_color_env_empty(create_and_test_logger, monkeypatch):
    """An empty FORCE_COLOR is the same as an unset one."""
    monkeypatch.setenv("FORCE_COLOR", "")
    create_and_test_logger(no_color=True, validator=lambda line: "\x1b[" not in line)


if sys.version_info >= (3, 13):

    @pytest.mark.parametrize("tty", [True, False])
    def test_formatException(tty: bool, monkeypatch):
        stream = unittest.mock.Mock()
        stream.isatty = unittest.mock.Mock(return_value=tty)

        formatter = colorlog.ColoredFormatter(stream=stream)
        try:
            raise KeyError("test")
        except KeyError:
            ei = sys.exc_info()
            text = formatter.formatException(ei)

        assert ("\x1b[" in text) == tty
