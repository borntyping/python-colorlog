"""Test the colorlog.wrappers module."""

import contextlib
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


@pytest.mark.parametrize("use_filename", [True, False])
@pytest.mark.parametrize("force_color", [True, False])
def test_basic_config_file_colors(tmp_path, monkeypatch, use_filename, force_color):
    monkeypatch.setattr(logging.root, "handlers", [])
    if force_color:
        monkeypatch.setenv("FORCE_COLOR", "1")

    logfile = tmp_path / "app.log"
    with contextlib.ExitStack() as resources:
        if use_filename:
            colorlog.basicConfig(filename=logfile)
        else:
            stream = resources.enter_context(logfile.open("w", encoding="utf-8"))
            colorlog.basicConfig(stream=stream)
        resources.callback(logging.root.handlers[0].close)
        logging.root.warning("warning to a file")

    contents = logfile.read_text(encoding="utf-8")
    assert "warning to a file" in contents
    assert ("\x1b[" in contents) == force_color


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
