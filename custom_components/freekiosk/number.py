"""Brightness control for a FreeKiosk tablet."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity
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
    """Add the brightness number."""
    coordinator: FreeKioskCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [FreeKioskBrightness(coordinator, entry.title, entry.entry_id)]
    )


class FreeKioskBrightness(CoordinatorEntity[FreeKioskCoordinator], NumberEntity):
    """Set the tablet brightness from the shared status payload."""

    _attr_has_entity_name = True
    _attr_translation_key = "brightness_level"
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1

    def __init__(
        self,
        coordinator: FreeKioskCoordinator,
        device_name: str,
        entry_id: str,
    ) -> None:
        """Set the same unique id the previous integration used."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_br_num"
        self.entity_id = f"number.{slugify(device_name)}_brightness"
        self._attr_device_info = device_info(device_name, entry_id)

    @property
    def native_value(self) -> float | None:
        """Return the brightness percentage from the latest status."""
        value = self.coordinator.section("screen").get("brightness")
        if isinstance(value, (int, float)):
            return float(value)
        return None

    async def async_set_native_value(self, value: float) -> None:
        """POST the brightness percentage."""
        await self.coordinator.async_send_command(
            "brightness", json_body={"value": int(value)}
        )
