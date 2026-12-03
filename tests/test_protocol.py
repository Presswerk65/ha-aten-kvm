"""Tests for the ATEN command framing."""

import asyncio

import pytest

from custom_components.aten_kvm.protocol import (
    AtenCommandError,
    async_send_command,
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

class FakeConnection:
    """Serial connection returning predefined chunks, then blocking."""

    def __init__(self, *chunks: bytes) -> None:
        self.chunks = list(chunks)
        self.written: list[bytes] = []

    async def write(self, data: bytes) -> None:
        self.written.append(data)

    async def read(self, n: int = -1) -> bytes:
        if self.chunks:
            return self.chunks.pop(0)
        await asyncio.sleep(10)
        return b""


def test_validate_response_ignores_echo_before_ok() -> None:
    validate_response(b"open\r\n\r\nCommand OK\r\n")


@pytest.mark.parametrize(
    "chunks",
    [
        (b"Command OK\r\n",),
        (b"open\r\n", b"Command OK\r\n"),
        (b"op", b"en\r\nComm", b"and OK\r\n"),
        (b"\r\nCommand OK\r",),
    ],
)
def test_send_command_accepts_ok(chunks: tuple[bytes, ...]) -> None:
    connection = FakeConnection(*chunks)
    asyncio.run(async_send_command(connection, b"open\r\n", 0.2))
    assert connection.written == [b"open\r\n"]


def test_send_command_rejects_command_incorrect() -> None:
    connection = FakeConnection(b"sw i03\r\n", b"Command incorrect\r\n")
    with pytest.raises(AtenCommandError):
        asyncio.run(async_send_command(connection, b"sw i03\r\n", 0.2))


def test_send_command_times_out_without_reply() -> None:
    with pytest.raises(TimeoutError):
        asyncio.run(async_send_command(FakeConnection(), b"open\r\n", 0.1))


def test_send_command_reports_garbage_reply() -> None:
    with pytest.raises(AtenCommandError, match="garbage"):
        asyncio.run(async_send_command(FakeConnection(b"garbage"), b"open\r\n", 0.1))
