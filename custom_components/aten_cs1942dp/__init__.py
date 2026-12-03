"""ATEN CS1942DP Home Assistant integration."""

from __future__ import annotations

import asyncio
from contextlib import suppress
from typing import TYPE_CHECKING

from .const import BAUDRATE, SERIAL_TIMEOUT
from .protocol import AtenCommandError, switch_command, validate_response

if TYPE_CHECKING:
    import serialx
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

PLATFORMS = ["select"]


class AtenCS1942DP:
    """Communicate with an ATEN CS1942DP over RS-232."""

    def __init__(self, device: str) -> None:
        self.device = device
        self._lock = asyncio.Lock()

    async def async_switch_port(self, port: int) -> None:
        """Switch the KVM to port 1 or 2 and verify each command."""
        import serialx
        from homeassistant.exceptions import HomeAssistantError

        async with self._lock:
            try:
                async with asyncio.timeout(SERIAL_TIMEOUT):
                    async with serialx.async_serial_for_url(
                        self.device,
                        baudrate=BAUDRATE,
                        read_timeout=SERIAL_TIMEOUT,
                        write_timeout=SERIAL_TIMEOUT,
                    ) as connection:
                        opened = False
                        try:
                            await self._async_send(connection, b"open\r\n")
                            opened = True
                            await self._async_send(connection, switch_command(port))
                        finally:
                            if opened:
                                with suppress(
                                    AtenCommandError,
                                    OSError,
                                    TimeoutError,
                                    serialx.SerialException,
                                ):
                                    await self._async_send(connection, b"close\r\n")
            except (OSError, TimeoutError, serialx.SerialException) as err:
                raise HomeAssistantError(
                    f"Could not communicate with the KVM on {self.device}"
                ) from err
            except AtenCommandError as err:
                raise HomeAssistantError(str(err)) from err

    @staticmethod
    async def _async_send(connection: serialx.AsyncSerial, command: bytes) -> None:
        await connection.write(command)
        response = await connection.readline()
        validate_response(response)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up the KVM from a config entry."""
    device = AtenCS1942DP(entry.data["device"])
    entry.runtime_data = device
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the KVM config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)