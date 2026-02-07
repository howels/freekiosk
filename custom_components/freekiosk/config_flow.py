import voluptuous as vol
import requests
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_NAME

DOMAIN = "freekiosk"

class FreeKioskConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                host = user_input[CONF_HOST]
                port = user_input[CONF_PORT]
                password = user_input.get(CONF_PASSWORD)
                
                url = f"http://{host}:{port}/api/status"
                headers = {"X-Api-Key": password} if password else {}

                response = await self.hass.async_add_executor_job(
                    lambda: requests.get(url, headers=headers, timeout=5)
                )
                
                if response.status_code == 200:
                    # El título de la entrada será el nombre que el usuario elija
                    return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)
                elif response.status_code in [401, 403]:
                    errors["base"] = "invalid_auth"
                else:
                    errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_NAME, default="Tablet"): str,
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=8080): int,
                vol.Optional(CONF_PASSWORD): str,
            }),
            errors=errors
        )