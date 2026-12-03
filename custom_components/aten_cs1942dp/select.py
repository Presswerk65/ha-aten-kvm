"""Select platform for the ATEN CS1942DP integration."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import AtenCS1942DP
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the KVM port selector."""
    async_add_entities([AtenPortSelect(entry, entry.runtime_data)])


class AtenPortSelect(SelectEntity):
    """Select the active KVM input port."""

    _attr_has_entity_name = True
    _attr_name = "Active computer"
    _attr_options = ["computer_1", "computer_2"]
    _attr_icon = "mdi:video-input-hdmi"

    def __init__(self, entry: ConfigEntry, device: AtenCS1942DP) -> None:
        self._device = device
        self._attr_unique_id = f"{entry.entry_id}_active_computer"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "manufacturer": "ATEN",
            "model": "CS1942DP",
            "name": "ATEN CS1942DP",
        }
        self._attr_current_option = "computer_1"

    async def async_select_option(self, option: str) -> None:
        """Switch the KVM and update the remembered selection."""
        port = self._attr_options.index(option) + 1
        await self._device.async_switch_port(port)
        self._attr_current_option = option
        self.async_write_ha_state()

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        """Explain that the device does not report external port changes."""
        return {"state_source": "last_command_from_home_assistant"}