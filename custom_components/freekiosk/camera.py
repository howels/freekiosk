import httpx
from homeassistant.components.camera import Camera
from homeassistant.util import slugify

DOMAIN = "freekiosk"

async def async_setup_entry(hass, entry, async_add_entities):
    config = entry.data
    device_name = entry.title
    h, p, pw = config["host"], config["port"], config.get("password")
    
    async_add_entities([
        FreeKioskCam(device_name, "Back Camera", f"http://{h}:{p}/api/camera/photo?camera=back", pw, entry.entry_id, "back", "back_camera"),
        FreeKioskCam(device_name, "Front Camera", f"http://{h}:{p}/api/camera/photo?camera=front", pw, entry.entry_id, "front", "front_camera"),
        FreeKioskCam(device_name, "Screen Capture", f"http://{h}:{p}/api/screenshot", pw, entry.entry_id, "scr", "screen_capture")
    ])

class FreeKioskCam(Camera):
    def __init__(self, device_name, label, url, password, entry_id, suffix, translation_key):
        super().__init__()
        self._url = url
        self._password = password
        self._attr_has_entity_name = True
        self._attr_translation_key = translation_key
        self.entity_id = f"camera.{slugify(device_name)}_{slugify(label)}"
        self._attr_unique_id = f"{entry_id}_{suffix}"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}

    async def async_camera_image(self, width=None, height=None):
        headers = {"X-Api-Key": self._password} if self._password else {}
        try:
            async with httpx.AsyncClient() as client:
                r = await client.get(self._url, headers=headers, timeout=10)
                return r.content if r.status_code == 200 else None
        except Exception:
            return None