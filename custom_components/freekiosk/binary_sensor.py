"""Binary sensors for a FreeKiosk tablet."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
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
    """Add binary sensors that share the tablet coordinator."""
    coordinator: FreeKioskCoordinator = hass.data[DOMAIN][entry.entry_id]
    device_name = entry.title
    entry_id = entry.entry_id
    async_add_entities(
        [
            FreeKioskBinarySensor(
                coordinator,
                device_name,
                entry_id,
                "Screen State",
                "screen",
                "screen",
                "on",
                None,
            ),
            FreeKioskBinarySensor(
                coordinator,
                device_name,
                entry_id,
                "Charging",
                "charging",
                "battery",
                "charging",
                BinarySensorDeviceClass.BATTERY_CHARGING,
            ),
            FreeKioskBinarySensor(
                coordinator,
                device_name,
                entry_id,
                "Screensaver",
                "screensaver",
                "screen",
                "screensaverActive",
                None,
            ),
        ]
    )


class FreeKioskBinarySensor(
    CoordinatorEntity[FreeKioskCoordinator], BinarySensorEntity
):
    """One boolean from the shared status payload."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: FreeKioskCoordinator,
        device_name: str,
        entry_id: str,
        label: str,
        translation_key: str,
        section: str,
        subkey: str,
        device_class: BinarySensorDeviceClass | None,
    ) -> None:
        """Set the same unique id the previous integration used."""
        super().__init__(coordinator)
        self._section = section
        self._subkey = subkey
        self._attr_translation_key = translation_key
        self._attr_device_class = device_class
        object_id = slugify(label)
        self._attr_unique_id = f"{entry_id}_{object_id}"
        self.entity_id = f"binary_sensor.{slugify(device_name)}_{object_id}"
        self._attr_device_info = device_info(device_name, entry_id)

    @property
    def is_on(self) -> bool | None:
        """Return the boolean from the latest status payload."""
        value = self.coordinator.section(self._section).get(self._subkey)
        if isinstance(value, bool):
            return value
        return None
