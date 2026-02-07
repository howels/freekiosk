import requests
from homeassistant.components.number import NumberEntity
from homeassistant.util import slugify

DOMAIN = "freekiosk"

async def async_setup_entry(hass, entry, async_add_entities):
    config = entry.data
    device_name = entry.title
    url = f"http://{config['host']}:{config['port']}/api/brightness"
    pw = config.get("password")
    
    async_add_entities([FreeKioskBrightness(device_name, url, pw, entry.entry_id)])

class FreeKioskBrightness(NumberEntity):
    def __init__(self, device_name, url, password, entry_id):
        self._url = url
        self._pw = password
        self._attr_has_entity_name = True
        self._attr_translation_key = "brightness_level"
        self.entity_id = f"number.{slugify(device_name)}_brightness"
        self._attr_unique_id = f"{entry_id}_br_num"
        self._attr_native_min_value = 0
        self._attr_native_max_value = 100
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    def set_native_value(self, value):
        headers = {"X-Api-Key": self._pw} if self._pw else {}
        try:
            requests.post(self._url, json={"value": int(value)}, headers=headers, timeout=5)
        except Exception:
            pass