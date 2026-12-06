"""Test the colorlog.wrappers module."""

import logging

import pytest

import colorlog


def test_logging_module(test_logger):
    test_logger(logging)


def test_colorlog_module(test_logger):
    test_logger(colorlog)


def test_colorlog_basicConfig(test_logger):
    colorlog.basicConfig()
    test_logger(colorlog.getLogger())


def test_reexports():
    assert colorlog.root is logging.root
    assert colorlog.getLogger is logging.getLogger
    assert colorlog.StreamHandler is logging.StreamHandler

    assert colorlog.CRITICAL is logging.CRITICAL
    assert colorlog.FATAL is logging.FATAL
    assert colorlog.ERROR is logging.ERROR
    assert colorlog.WARNING is logging.WARNING
    assert colorlog.WARN is logging.WARN
    assert colorlog.INFO is logging.INFO
    assert colorlog.DEBUG is logging.DEBUG
    assert colorlog.NOTSET is logging.NOTSET


def test_wrappers():
    assert colorlog.debug is not logging.debug
    assert colorlog.info is not logging.info
    assert colorlog.warning is not logging.warning
    assert colorlog.error is not logging.error
    assert colorlog.critical is not logging.critical
    assert colorlog.log is not logging.log
    assert colorlog.exception is not logging.exception


@pytest.mark.parametrize("style", ["%", "{", "$"])
def test_basicConfig_default_format_styles(style, reset_loggers, monkeypatch):
    monkeypatch.setenv("FORCE_COLOR", "1")
    colorlog.basicConfig(style=style)
    record = logging.makeLogRecord(
        {"name": "example", "levelname": "INFO", "msg": "message"}
    )
    formatter = logging.root.handlers[0].formatter
    assert formatter.format(record) == "\x1b[32mINFO\x1b[0m:example:message\x1b[0m"


@pytest.mark.parametrize(
    "style, fmt", [("%", "%(message)s"), ("{", "{message}"), ("$", "${message}")]
)
def test_basicConfig_explicit_format_styles(style, fmt, reset_loggers):
    colorlog.basicConfig(style=style, format=fmt, reset=False)
    record = logging.makeLogRecord({"msg": "message"})
    assert logging.root.handlers[0].formatter.format(record) == "message"
