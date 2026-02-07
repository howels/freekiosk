import requests
from homeassistant.components.switch import SwitchEntity
from homeassistant.util import slugify

DOMAIN = "freekiosk"

async def async_setup_entry(hass, entry, async_add_entities):
    config = entry.data
    device_name = entry.title
    base = f"http://{config['host']}:{config['port']}/api"
    pw = config.get("password")
    
    async_add_entities([
        FreeKioskSwitch(device_name, "Screen", "screen", base, pw, entry.entry_id, "screen"),
        FreeKioskSwitch(device_name, "Screensaver", "screensaver", base, pw, entry.entry_id, "screensaver")
    ])

class FreeKioskSwitch(SwitchEntity):
    def __init__(self, device_name, label, endpoint, base_url, password, entry_id, translation_key):
        self._base = base_url
        self._end = endpoint
        self._pw = password
        self._attr_has_entity_name = True
        self._attr_translation_key = translation_key
        self.entity_id = f"switch.{slugify(device_name)}_{slugify(label)}"
        self._attr_unique_id = f"{entry_id}_sw_{endpoint}"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    def turn_on(self, **kwargs):
        self._post("on")

    def turn_off(self, **kwargs):
        self._post("off")
    
    def _post(self, cmd):
        headers = {"X-Api-Key": self._pw} if self._pw else {}
        try:
            requests.post(f"{self._base}/{self._end}/{cmd}", headers=headers, timeout=5)
        except Exception:
            pass