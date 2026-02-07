# FreeKiosk Home Assistant Integration

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Maintainer](https://img.shields.io/badge/maintainer-RushB--fr-orange)

Control and monitor your Android tablet running the **FreeKiosk** app directly from Home Assistant. This integration provides full access to sensors, camera feeds, and remote commands.

## ✨ Features

- 📊 **Complete Monitoring**: Battery level, screen brightness, ambient light, WiFi signal (RSSI), RAM, and Storage usage.
- 🔋 **Power Management**: Binary sensors for charging status, screen state, and screensaver activity.
- 📷 **Triple Camera Support**: Real-time stills from Front Camera, Back Camera, and a live Screen Capture (Screenshot).
- 🎮 **Remote Control**: 
  - Turn screen ON/OFF.
  - Enable/Deactivate screensaver.
  - Adjust screen brightness (0-100%).
  - Reboot the device (Device Owner required).
  - Refresh the Kiosk browser.
- 🌍 **Localization**: English (default) and Spanish (full interface translation).

## 🛠 Installation

### Option 1: Manual
1. Download the `freekiosk` folder from this repository.
2. Copy the folder to your Home Assistant `custom_components/` directory.
3. Restart Home Assistant.
4. Go to **Settings > Devices & Services > Add Integration** and search for **FreeKiosk**.

## ⚙️ Configuration

When adding the integration, you will be prompted for:
- **Host**: The IP address of your tablet.
- **Port**: Usually `8080`.
- **Password**: Your API Key (if configured in the app).

## 🗂 Entities Provided

| Platform | Description |
| --- | --- |
| `sensor` | Battery, Brightness, Light, WiFi, RAM (Total/Avail), Storage (Total/Avail) |
| `binary_sensor` | Screen Power, Charging, Screensaver Active |
| `camera` | Front, Back, and Screen Capture |
| `switch` | Screen Power, Screensaver Mode |
| `number` | Brightness Level Control |
| `button` | Reboot Device, Reload Browser |

## ⚠️ Important Notes

- **Screen Off/Reboot**: According to Android security, the `reboot` command and physical `screen off` require the FreeKiosk app to be set as **Device Owner**. Without this, the `screen off` command will only dim the screen to 0%.
- **Updates**: If you are upgrading from an older version and see duplicate or "unavailable" entities, please remove the integration and add it again to clean up the entity registry.

## 🤝 Contributing
Feel free to open issues or pull requests to improve the integration.

## 📄 License
This project is licensed under the MIT License.