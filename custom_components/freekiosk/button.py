"""Buttons for a FreeKiosk tablet."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import slugify

from .const import DOMAIN
from .coordinator import FreeKioskCoordinator, device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add reboot and reload buttons."""
    coordinator: FreeKioskCoordinator = hass.data[DOMAIN][entry.entry_id]
    device_name = entry.title
    entry_id = entry.entry_id
    async_add_entities(
        [
            FreeKioskButton(
                coordinator,
                device_name,
                entry_id,
                "Reboot",
                "reboot",
                "mdi:restart",
                "reboot",
            ),
            FreeKioskButton(
                coordinator,
                device_name,
                entry_id,
                "Reload",
                "reload",
                "mdi:refresh",
                "reload",
            ),
        ]
    )


class FreeKioskButton(ButtonEntity):
    """A command that does not poll."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: FreeKioskCoordinator,
        device_name: str,
        entry_id: str,
        label: str,
        endpoint: str,
        icon: str,
        translation_key: str,
    ) -> None:
        """Set the same unique id the previous integration used."""
        self._coordinator = coordinator
        self._endpoint = endpoint
        self._attr_translation_key = translation_key
        self._attr_icon = icon
        self._attr_unique_id = f"{entry_id}_btn_{endpoint}"
        self.entity_id = f"button.{slugify(device_name)}_{slugify(label)}"
        self._attr_device_info = device_info(device_name, entry_id)

    async def async_press(self) -> None:
        """POST the command."""
        await self._coordinator.async_send_command(self._endpoint)
