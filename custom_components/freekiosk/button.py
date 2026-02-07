import requests
from homeassistant.components.button import ButtonEntity
from homeassistant.util import slugify

DOMAIN = "freekiosk"

async def async_setup_entry(hass, entry, async_add_entities):
    config = entry.data
    device_name = entry.title
    base = f"http://{config['host']}:{config['port']}/api"
    pw = config.get("password")
    
    async_add_entities([
        FreeKioskBtn(device_name, "Reboot", "reboot", base, pw, entry.entry_id, "mdi:restart", "reboot"),
        FreeKioskBtn(device_name, "Reload", "reload", base, pw, entry.entry_id, "mdi:refresh", "reload")
    ])

class FreeKioskBtn(ButtonEntity):
    def __init__(self, device_name, label, endpoint, base_url, password, entry_id, icon, translation_key):
        self._url = f"{base_url}/{endpoint}"
        self._pw = password
        self._attr_has_entity_name = True
        self._attr_translation_key = translation_key
        self._attr_icon = icon
        self.entity_id = f"button.{slugify(device_name)}_{slugify(label)}"
        self._attr_unique_id = f"{entry_id}_btn_{endpoint}"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    def press(self):
        headers = {"X-Api-Key": self._pw} if self._pw else {}
        try:
            requests.post(self._url, headers=headers, timeout=5)
        except Exception:
            pass