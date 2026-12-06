"""Constants for the FreeKiosk integration."""

from datetime import timedelta

DOMAIN = "freekiosk"

PLATFORMS: list[str] = [
    "sensor",
    "binary_sensor",
    "camera",
    "switch",
    "number",
    "button",
]

UPDATE_INTERVAL = timedelta(seconds=30)
STATUS_TIMEOUT = 5
COMMAND_TIMEOUT = 5
