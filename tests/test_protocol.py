"""Tests for the ATEN command framing."""

import pytest

from custom_components.aten_cs1942dp.protocol import (
    AtenCommandError,
    switch_command,
    validate_response,
)


@pytest.mark.parametrize(
    ("port", "expected"),
    [(1, b"sw i01\r\n"), (2, b"sw i02\r\n")],
)
def test_switch_command(port: int, expected: bytes) -> None:
    assert switch_command(port) == expected


@pytest.mark.parametrize("port", [0, 3, -1])
def test_switch_command_rejects_invalid_port(port: int) -> None:
    with pytest.raises(ValueError):
        switch_command(port)


def test_validate_response_accepts_command_ok() -> None:
    validate_response(b"Command OK\r\n")


def test_validate_response_rejects_command_incorrect() -> None:
    with pytest.raises(AtenCommandError):
        validate_response(b"Command incorrect\r\n")


def test_validate_response_rejects_empty_response() -> None:
    with pytest.raises(AtenCommandError):
        validate_response(b"")