"""Config flow for the ATEN CS1942DP integration."""

from __future__ import annotations

import asyncio

import serialx
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.selector import SerialPortSelector

from .const import BAUDRATE, CONF_DEVICE, DOMAIN, SERIAL_TIMEOUT
from .protocol import AtenCommandError, validate_response


class AtenCS1942DPConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle setup for an ATEN CS1942DP."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors: dict[str, str] = {}
        if user_input is not None:
            device = user_input[CONF_DEVICE]
            self._async_abort_entries_match({CONF_DEVICE: device})
            try:
                await self._async_test_connection(device)
            except (OSError, TimeoutError, serialx.SerialException, AtenCommandError):
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title="ATEN CS1942DP",
                    data={CONF_DEVICE: device},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_DEVICE): SerialPortSelector()}
            ),
            errors=errors,
        )

    @staticmethod
    async def _async_test_connection(device: str) -> None:
        async with asyncio.timeout(SERIAL_TIMEOUT):
            async with serialx.async_serial_for_url(
                device,
                baudrate=BAUDRATE,
                read_timeout=SERIAL_TIMEOUT,
                write_timeout=SERIAL_TIMEOUT,
            ) as connection:
                await connection.write(b"open\r\n")
                validate_response(await connection.readline())
                await connection.write(b"close\r\n")
                validate_response(await connection.readline())