"""Switches for a FreeKiosk tablet."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .const import DOMAIN
from .coordinator import FreeKioskCoordinator, device_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add the screen and screensaver switches."""
    coordinator: FreeKioskCoordinator = hass.data[DOMAIN][entry.entry_id]
    device_name = entry.title
    entry_id = entry.entry_id
    async_add_entities(
        [
            FreeKioskSwitch(
                coordinator, device_name, entry_id, "Screen", "screen", "screen"
            ),
            FreeKioskSwitch(
                coordinator,
                device_name,
                entry_id,
                "Screensaver",
                "screensaver",
                "screensaver",
            ),
        ]
    )


class FreeKioskSwitch(CoordinatorEntity[FreeKioskCoordinator], SwitchEntity):
    """A tablet command that is also reported in ``/api/status``."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: FreeKioskCoordinator,
        device_name: str,
        entry_id: str,
        label: str,
        endpoint: str,
        translation_key: str,
    ) -> None:
        """Set the same unique id the previous integration used."""
        super().__init__(coordinator)
        self._endpoint = endpoint
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{entry_id}_sw_{endpoint}"
        self.entity_id = f"switch.{slugify(device_name)}_{slugify(label)}"
        self._attr_device_info = device_info(device_name, entry_id)

    @property
    def is_on(self) -> bool | None:
        """Return the physical screen state.

        ``/api/screensaver`` enables a setting. The status payload reports
        whether the overlay is showing, which is a different value, so that
        switch stays unknown.
        """
        if self._endpoint != "screen":
            return None
        value = self.coordinator.section("screen").get("on")
        if isinstance(value, bool):
            return value
        return None

    async def async_turn_on(self, **kwargs: object) -> None:
        """Send the on command."""
        await self.coordinator.async_send_command(f"{self._endpoint}/on")

    async def async_turn_off(self, **kwargs: object) -> None:
        """Send the off command."""
        await self.coordinator.async_send_command(f"{self._endpoint}/off")
