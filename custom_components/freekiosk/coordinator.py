"""One shared status fetch for a FreeKiosk tablet."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from aiohttp import ClientError, ClientTimeout

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import COMMAND_TIMEOUT, DOMAIN, STATUS_TIMEOUT, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


class FreeKioskApiError(Exception):
    """The tablet did not return a usable response."""


class FreeKioskAuthError(FreeKioskApiError):
    """The tablet rejected the API key."""


def device_info(device_name: str, entry_id: str) -> dict[str, Any]:
    """Return the device registry link shared by every entity."""
    return {"identifiers": {(DOMAIN, entry_id)}, "name": device_name}


class FreeKioskCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetch ``/api/status`` once per interval for every entity."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Store the tablet address and start the update schedule."""
        self.host: str = entry.data[CONF_HOST]
        self.port: int = int(entry.data[CONF_PORT])
        password = entry.data.get(CONF_PASSWORD)
        self.api_key: str | None = password or None
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=entry.title,
            update_interval=UPDATE_INTERVAL,
        )

    @property
    def base_url(self) -> str:
        """Return the tablet API root."""
        return f"http://{self.host}:{self.port}/api"

    def section(self, key: str) -> dict[str, Any]:
        """Return one object from the latest status payload."""
        data = self.data
        if not isinstance(data, dict):
            return {}
        value = data.get(key)
        if isinstance(value, dict):
            return value
        return {}

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch the tablet status."""
        try:
            payload = await async_api_request(
                self.hass,
                "GET",
                f"{self.base_url}/status",
                self.api_key,
                timeout=STATUS_TIMEOUT,
            )
        except FreeKioskAuthError as err:
            raise UpdateFailed(f"{self.host}: API key was rejected") from err
        except FreeKioskApiError as err:
            raise UpdateFailed(f"{self.host}: {err}") from err

        if not isinstance(payload, dict) or not payload.get("success"):
            raise UpdateFailed("status response was not successful")
        data = payload.get("data")
        if isinstance(data, dict):
            return data
        return {}

    async def async_send_command(
        self, path: str, *, json_body: dict[str, Any] | None = None
    ) -> None:
        """POST a command, then refresh status without blocking on that GET."""
        try:
            await async_api_request(
                self.hass,
                "POST",
                f"{self.base_url}/{path}",
                self.api_key,
                json_body=json_body,
                timeout=COMMAND_TIMEOUT,
            )
        except FreeKioskApiError as err:
            _LOGGER.warning("%s command %s failed: %s", self.name, path, err)
            return
        entry = self.config_entry
        if entry is None:
            return
        entry.async_create_background_task(
            self.hass,
            self.async_refresh(),
            name=f"{DOMAIN} {self.name} refresh after {path}",
        )


async def async_api_request(
    hass: HomeAssistant,
    method: str,
    url: str,
    api_key: str | None,
    *,
    json_body: dict[str, Any] | None = None,
    timeout: float,
) -> dict[str, Any] | bytes:
    """Perform one HTTP request against the tablet."""
    session = async_get_clientsession(hass)
    headers = {"X-Api-Key": api_key} if api_key else {}
    try:
        async with asyncio.timeout(timeout):
            async with session.request(
                method,
                url,
                headers=headers,
                json=json_body,
                timeout=ClientTimeout(total=timeout),
            ) as response:
                if response.status in (401, 403):
                    raise FreeKioskAuthError("API key was rejected")
                if response.status >= 400:
                    raise FreeKioskApiError(f"HTTP {response.status}")
                content_type = response.content_type or ""
                if "json" in content_type:
                    payload = await response.json(content_type=None)
                    if not isinstance(payload, dict):
                        raise FreeKioskApiError("response was not a JSON object")
                    return payload
                return await response.read()
    except TimeoutError as err:
        raise FreeKioskApiError("request timed out") from err
    except ClientError as err:
        raise FreeKioskApiError("tablet did not answer") from err
