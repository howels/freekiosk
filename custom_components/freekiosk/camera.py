"""Cameras for a FreeKiosk tablet."""

from __future__ import annotations

from homeassistant.components.camera import Camera
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import slugify

from .const import DOMAIN
from .coordinator import (
    FreeKioskApiError,
    FreeKioskCoordinator,
    async_api_request,
    device_info,
)

CAMERA_TIMEOUT = 10


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add cameras. Images are fetched only when Home Assistant asks."""
    coordinator: FreeKioskCoordinator = hass.data[DOMAIN][entry.entry_id]
    device_name = entry.title
    entry_id = entry.entry_id
    async_add_entities(
        [
            FreeKioskCamera(
                coordinator,
                device_name,
                entry_id,
                "Back Camera",
                "camera/photo?camera=back",
                "back",
                "back_camera",
            ),
            FreeKioskCamera(
                coordinator,
                device_name,
                entry_id,
                "Front Camera",
                "camera/photo?camera=front",
                "front",
                "front_camera",
            ),
            FreeKioskCamera(
                coordinator,
                device_name,
                entry_id,
                "Screen Capture",
                "screenshot",
                "scr",
                "screen_capture",
            ),
        ]
    )


class FreeKioskCamera(Camera):
    """A still image from the tablet."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: FreeKioskCoordinator,
        device_name: str,
        entry_id: str,
        label: str,
        path: str,
        suffix: str,
        translation_key: str,
    ) -> None:
        """Set the same unique id the previous integration used."""
        super().__init__()
        self._coordinator = coordinator
        self._path = path
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{entry_id}_{suffix}"
        self.entity_id = f"camera.{slugify(device_name)}_{slugify(label)}"
        self._attr_device_info = device_info(device_name, entry_id)

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        """Fetch one image. Setup never calls this."""
        try:
            payload = await async_api_request(
                self.hass,
                "GET",
                f"{self._coordinator.base_url}/{self._path}",
                self._coordinator.api_key,
                timeout=CAMERA_TIMEOUT,
            )
        except FreeKioskApiError:
            return None
        if isinstance(payload, bytes):
            return payload
        return None
