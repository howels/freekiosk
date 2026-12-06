"""Config flow for FreeKiosk."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PASSWORD, CONF_PORT

from .const import DOMAIN
from .coordinator import FreeKioskApiError, FreeKioskAuthError, async_api_request

_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_NAME, default="Tablet"): str,
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_PORT, default=8080): int,
        vol.Optional(CONF_PASSWORD): str,
    }
)


class FreeKioskConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a FreeKiosk config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the tablet address and test ``/api/status`` once."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._async_test_connection(user_input)
            if not errors:
                return self.async_create_entry(
                    title=user_input[CONF_NAME], data=user_input
                )

        return self.async_show_form(
            step_id="user", data_schema=_SCHEMA, errors=errors
        )

    async def _async_test_connection(self, user_input: dict[str, Any]) -> dict[str, str]:
        """Return form errors, or an empty dict when the tablet answers."""
        host = user_input[CONF_HOST]
        port = user_input[CONF_PORT]
        password = user_input.get(CONF_PASSWORD) or None
        url = f"http://{host}:{port}/api/status"
        try:
            payload = await async_api_request(
                self.hass, "GET", url, password, timeout=5
            )
        except FreeKioskAuthError:
            return {"base": "invalid_auth"}
        except FreeKioskApiError:
            return {"base": "cannot_connect"}
        if not isinstance(payload, dict) or not payload.get("success"):
            return {"base": "cannot_connect"}
        return {}
