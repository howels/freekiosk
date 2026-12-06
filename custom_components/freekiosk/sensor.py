"""Status sensors for a FreeKiosk tablet."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    LIGHT_LUX,
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    UnitOfInformation,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .const import DOMAIN
from .coordinator import FreeKioskCoordinator, device_info


def _plain(section: str, key: str) -> Callable[[dict[str, Any]], Any]:
    def read(data: dict[str, Any]) -> Any:
        value = data.get(section)
        if isinstance(value, dict):
            return value.get(key)
        return None

    return read


def _light(data: dict[str, Any]) -> float | None:
    sensors = data.get("sensors")
    if not isinstance(sensors, dict):
        return None
    value = sensors.get("light")
    if value is None:
        return None
    return round(float(value), 0)


class SensorSpec:
    """One status value published as a sensor."""

    def __init__(
        self,
        object_id: str,
        translation_key: str,
        read: Callable[[dict[str, Any]], Any],
        *,
        unit: str | None = None,
        device_class: SensorDeviceClass | None = None,
        icon: str | None = None,
    ) -> None:
        """Store the entity identity and the JSON path."""
        self.object_id = object_id
        self.translation_key = translation_key
        self.read = read
        self.unit = unit
        self.device_class = device_class
        self.icon = icon


SENSORS: tuple[SensorSpec, ...] = (
    SensorSpec(
        "battery",
        "battery",
        _plain("battery", "level"),
        unit=PERCENTAGE,
        device_class=SensorDeviceClass.BATTERY,
    ),
    SensorSpec(
        "brightness",
        "brightness",
        _plain("screen", "brightness"),
        unit=PERCENTAGE,
    ),
    SensorSpec(
        "light",
        "light",
        _light,
        unit=LIGHT_LUX,
        device_class=SensorDeviceClass.ILLUMINANCE,
    ),
    SensorSpec(
        "wifi",
        "wifi",
        _plain("wifi", "rssi"),
        unit=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
    ),
    SensorSpec(
        "available_storage",
        "storage_available",
        _plain("storage", "availableMB"),
        unit=UnitOfInformation.MEGABYTES,
        icon="mdi:database",
    ),
    SensorSpec(
        "total_storage",
        "storage_total",
        _plain("storage", "totalMB"),
        unit=UnitOfInformation.MEGABYTES,
        icon="mdi:database-check",
    ),
    SensorSpec(
        "available_ram",
        "memory_available",
        _plain("memory", "availableMB"),
        unit=UnitOfInformation.MEGABYTES,
        icon="mdi:memory",
    ),
    SensorSpec(
        "total_ram",
        "memory_total",
        _plain("memory", "totalMB"),
        unit=UnitOfInformation.MEGABYTES,
        icon="mdi:memory-variant",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add sensors that share the tablet coordinator."""
    coordinator: FreeKioskCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        FreeKioskSensor(coordinator, entry.title, entry.entry_id, spec)
        for spec in SENSORS
    )


class FreeKioskSensor(CoordinatorEntity[FreeKioskCoordinator], SensorEntity):
    """One value from the shared status payload."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: FreeKioskCoordinator,
        device_name: str,
        entry_id: str,
        spec: SensorSpec,
    ) -> None:
        """Set the same unique id the previous integration used."""
        super().__init__(coordinator)
        self._read = spec.read
        self._attr_translation_key = spec.translation_key
        self._attr_native_unit_of_measurement = spec.unit
        self._attr_device_class = spec.device_class
        self._attr_icon = spec.icon
        self._attr_unique_id = f"{entry_id}_{spec.object_id}"
        self.entity_id = f"sensor.{slugify(device_name)}_{spec.object_id}"
        self._attr_device_info = device_info(device_name, entry_id)

    @property
    def native_value(self) -> Any:
        """Return the value from the latest status payload."""
        data = self.coordinator.data
        if not isinstance(data, dict):
            return None
        return self._read(data)
