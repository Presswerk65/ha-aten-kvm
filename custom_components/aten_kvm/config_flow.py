"""Config flow for the ATEN KVM integration."""

from __future__ import annotations

import asyncio
import logging

import serialx
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.selector import SerialPortSelector

from .const import BAUDRATE, CONF_DEVICE, DOMAIN, SERIAL_TIMEOUT
from .protocol import AtenCommandError, async_send_command

_LOGGER = logging.getLogger(__name__)


class AtenKVMConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle setup for a compatible ATEN KVM."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors: dict[str, str] = {}
        if user_input is not None:
            device = user_input[CONF_DEVICE]
            self._async_abort_entries_match({CONF_DEVICE: device})
            try:
                await self._async_test_connection(device)
            except (OSError, TimeoutError, serialx.SerialException, AtenCommandError) as err:
                _LOGGER.warning("Could not communicate with KVM on %s: %s", device, err)
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error testing KVM on %s", device)
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title="ATEN KVM",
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
        async with asyncio.timeout(SERIAL_TIMEOUT * 3):
            async with serialx.async_serial_for_url(
                device,
                baudrate=BAUDRATE,
                read_timeout=SERIAL_TIMEOUT,
                write_timeout=SERIAL_TIMEOUT,
            ) as connection:
                await async_send_command(connection, b"open\r\n", SERIAL_TIMEOUT)
                await async_send_command(connection, b"close\r\n", SERIAL_TIMEOUT)