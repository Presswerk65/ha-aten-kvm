"""ATEN KVM RS-232 protocol helpers."""

from __future__ import annotations

import asyncio
import logging
from typing import Protocol

_LOGGER = logging.getLogger(__package__)

_OK = "command ok"
_INCORRECT = "command incorrect"


class AtenCommandError(Exception):
    """Raised when the KVM rejects or does not answer a command."""


class _SerialConnection(Protocol):
    async def write(self, data: bytes) -> None: ...

    async def read(self, n: int = -1) -> bytes: ...


def switch_command(port: int) -> bytes:
    """Build the switch command for a one-based KVM input port."""
    if port not in (1, 2):
        raise ValueError("This integration supports ports 1 and 2 only")
    return f"sw i{port:02d}\r\n".encode("ascii")


def parse_response(response: bytes) -> bool | None:
    """Return True on success, False on rejection, None if incomplete.

    The KVM may echo the command and add blank lines or prompts around the
    acknowledgement, so the whole received buffer is searched.
    """
    text = response.decode("ascii", errors="replace").lower()
    if _INCORRECT in text:
        return False
    if _OK in text:
        return True
    return None


def validate_response(response: bytes) -> None:
    """Raise when an ATEN response indicates a failed command."""
    result = parse_response(response)
    if result is False:
        raise AtenCommandError(
            f"The KVM rejected the RS-232 command (received {response!r})"
        )
    if result is None:
        raise AtenCommandError(
            f"The KVM did not confirm the RS-232 command (received {response!r})"
        )


async def async_send_command(
    connection: _SerialConnection, command: bytes, timeout: float
) -> None:
    """Send a command and wait until the KVM acknowledges or rejects it."""
    _LOGGER.debug("Sending %r", command)
    await connection.write(command)
    buffer = b""
    try:
        async with asyncio.timeout(timeout):
            while parse_response(buffer) is None:
                chunk = await connection.read(256)
                if not chunk:
                    break
                _LOGGER.debug("Received %r", chunk)
                buffer += chunk
    except TimeoutError:
        if not buffer:
            raise TimeoutError(
                f"No reply from the KVM to {command!r} within {timeout}s"
            ) from None
    validate_response(buffer)
