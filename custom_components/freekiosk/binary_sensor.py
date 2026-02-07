from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.util import slugify
from .sensor import FreeKioskData

DOMAIN = "freekiosk"

async def async_setup_entry(hass, entry, async_add_entities):
    config = entry.data
    device_name = entry.title
    coordinator = FreeKioskData(config["host"], config["port"], config.get("password"))
    
    async_add_entities([
        FreeKioskBinary(coordinator, device_name, "Screen State", "screen", "power", entry.entry_id, "on", "screen"),
        FreeKioskBinary(coordinator, device_name, "Charging", "battery", BinarySensorDeviceClass.BATTERY_CHARGING, entry.entry_id, "charging", "charging"),
        FreeKioskBinary(coordinator, device_name, "Screensaver", "screen", None, entry.entry_id, "screensaverActive", "screensaver")
    ], True)

class FreeKioskBinary(BinarySensorEntity):
    def __init__(self, coordinator, device_name, label, key, dev_class, entry_id, subkey, translation_key):
        self._coordinator = coordinator
        self._key = key
        self._subkey = subkey
        self._attr_has_entity_name = True
        self._attr_translation_key = translation_key
        self.entity_id = f"binary_sensor.{slugify(device_name)}_{slugify(label)}"
        self._attr_unique_id = f"{entry_id}_{slugify(label)}"
        self._attr_device_class = dev_class
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    @property
    def is_on(self):
        return self._coordinator.data.get(self._key, {}).get(self._subkey)

    def update(self):
        self._coordinator.update()