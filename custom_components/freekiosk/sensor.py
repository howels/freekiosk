import logging
import requests
from datetime import timedelta
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import (
    PERCENTAGE, CONF_HOST, CONF_PORT, CONF_PASSWORD,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT, LIGHT_LUX,
    UnitOfInformation
)
from homeassistant.util import slugify

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(seconds=30)
DOMAIN = "freekiosk"

async def async_setup_entry(hass, entry, async_add_entities):
    config = entry.data
    device_name = entry.title 
    coordinator = FreeKioskData(config[CONF_HOST], config[CONF_PORT], config.get(CONF_PASSWORD))
    
    sensors = [
        FreeKioskBatterySensor(coordinator, device_name, entry.entry_id),
        FreeKioskBrightnessSensor(coordinator, device_name, entry.entry_id),
        FreeKioskLightSensor(coordinator, device_name, entry.entry_id),
        FreeKioskWifiSensor(coordinator, device_name, entry.entry_id),
        FreeKioskGenericSensor(coordinator, device_name, "Available Storage", "storage", "availableMB", UnitOfInformation.MEGABYTES, entry.entry_id, "mdi:database", "storage_available"),
        FreeKioskGenericSensor(coordinator, device_name, "Total Storage", "storage", "totalMB", UnitOfInformation.MEGABYTES, entry.entry_id, "mdi:database-check", "storage_total"),
        FreeKioskGenericSensor(coordinator, device_name, "Available RAM", "memory", "availableMB", UnitOfInformation.MEGABYTES, entry.entry_id, "mdi:memory", "memory_available"),
        FreeKioskGenericSensor(coordinator, device_name, "Total RAM", "memory", "totalMB", UnitOfInformation.MEGABYTES, entry.entry_id, "mdi:memory-variant", "memory_total")
    ]
    async_add_entities(sensors, True)

class FreeKioskData:
    def __init__(self, host, port, api_key):
        self.url = f"http://{host}:{port}/api/status"
        self.api_key = api_key
        self.data = {}

    def update(self):
        headers = {"X-Api-Key": self.api_key} if self.api_key else {}
        try:
            response = requests.get(self.url, headers=headers, timeout=10)
            if response.status_code == 200:
                json_res = response.json()
                if json_res.get("success"):
                    self.data = json_res.get("data", {})
        except Exception as e:
            _LOGGER.error("Error updating FreeKiosk data: %s", e)

class FreeKioskGenericSensor(SensorEntity):
    def __init__(self, coordinator, device_name, label, key, subkey, unit, entry_id, icon, translation_key):
        self._coordinator = coordinator
        self._key = key
        self._subkey = subkey
        self._attr_has_entity_name = True
        self._attr_translation_key = translation_key
        self._attr_icon = icon
        self.entity_id = f"sensor.{slugify(device_name)}_{slugify(label)}"
        self._attr_unique_id = f"{entry_id}_{slugify(label)}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    @property
    def native_value(self):
        return self._coordinator.data.get(self._key, {}).get(self._subkey)

    def update(self):
        self._coordinator.update()

class FreeKioskBatterySensor(SensorEntity):
    def __init__(self, coordinator, device_name, entry_id):
        self._coordinator = coordinator
        self._attr_has_entity_name = True
        self._attr_translation_key = "battery"
        self.entity_id = f"sensor.{slugify(device_name)}_battery"
        self._attr_unique_id = f"{entry_id}_battery"
        self._attr_device_class = "battery"
        self._attr_native_unit_of_measurement = PERCENTAGE
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    @property
    def native_value(self):
        return self._coordinator.data.get("battery", {}).get("level")

    def update(self):
        self._coordinator.update()

class FreeKioskBrightnessSensor(SensorEntity):
    def __init__(self, coordinator, device_name, entry_id):
        self._coordinator = coordinator
        self._attr_has_entity_name = True
        self._attr_translation_key = "brightness"
        self.entity_id = f"sensor.{slugify(device_name)}_brightness"
        self._attr_unique_id = f"{entry_id}_brightness"
        self._attr_native_unit_of_measurement = PERCENTAGE
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    @property
    def native_value(self):
        return self._coordinator.data.get("screen", {}).get("brightness")

    def update(self):
        self._coordinator.update()

class FreeKioskLightSensor(SensorEntity):
    def __init__(self, coordinator, device_name, entry_id):
        self._coordinator = coordinator
        self._attr_has_entity_name = True
        self._attr_translation_key = "light"
        self.entity_id = f"sensor.{slugify(device_name)}_light"
        self._attr_unique_id = f"{entry_id}_light"
        self._attr_device_class = "illuminance"
        self._attr_native_unit_of_measurement = LIGHT_LUX
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    @property
    def native_value(self):
        val = self._coordinator.data.get("sensors", {}).get("light")
        return round(float(val), 0) if val is not None else None

    def update(self):
        self._coordinator.update()

class FreeKioskWifiSensor(SensorEntity):
    def __init__(self, coordinator, device_name, entry_id):
        self._coordinator = coordinator
        self._attr_has_entity_name = True
        self._attr_translation_key = "wifi"
        self.entity_id = f"sensor.{slugify(device_name)}_wifi"
        self._attr_unique_id = f"{entry_id}_wifi"
        self._attr_device_class = "signal_strength"
        self._attr_native_unit_of_measurement = SIGNAL_STRENGTH_DECIBELS_MILLIWATT
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    @property
    def native_value(self):
        return self._coordinator.data.get("wifi", {}).get("rssi")

    def update(self):
        self._coordinator.update()