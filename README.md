# FreeKiosk Home Assistant Integration

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Platform](https://img.shields.io/badge/platform-Home%20Assistant-cls)

Control and monitor your Android tablet running the **FreeKiosk** app directly from Home Assistant. This integration provides access to sensors, camera feeds, and remote commands via a user-friendly interface.

## ✨ Features

- 📊 **Full Monitoring**: Battery level, screen brightness, ambient light, WiFi signal (RSSI), RAM, and Storage usage.
- 🔋 **Power Status**: Binary sensors for charging status, screen state, and screensaver activity.
- 📷 **Camera Support**: Real-time feeds from Front Camera, Back Camera, and Screen Capture (Screenshot).
- 🎮 **Remote Control**: 
  - Turn screen ON/OFF.
  - Enable/Deactivate screensaver.
  - Adjust brightness levels (0-100%).
  - Reboot device (Requires **Device Owner** status in the app).
  - Refresh the Kiosk browser.
- 🌍 **Localization**: English and Spanish supported for all entities.

## 🛠 Installation

### Option 1: HACS (Recommended)
This integration is compatible with **HACS**. To install:
1. Open **HACS** in your Home Assistant instance.
2. Click the three dots (`⋮`) in the top right corner and select **Custom repositories**.
3. Paste the repository URL: `https://github.com/silvelo/freekiosk`
4. Select **Integration** as the category.
5. Click **Add**, then find **FreeKiosk** in the list and click **Install**.
6. Restart Home Assistant.

### Option 2: Manual
1. Download the `freekiosk` folder from the `custom_components` directory.
2. Copy it into your Home Assistant's `custom_components/` folder.
3. Restart Home Assistant.

## ⚙️ Configuration

Once installed, go to **Settings > Devices & Services > Add Integration** and search for **FreeKiosk**. You will be prompted for:
- **Host**: The IP address of your tablet.
- **Port**: Defaults to `8080`.
- **Password**: Your API Key (if configured in the app).

> [!IMPORTANT]
> **Connection**: This integration works exclusively over **HTTP**. Ensure your tablet and Home Assistant are on the same local network.

## ⚠️ Important Notes

- **Screen Off/Reboot**: According to Android security, the `reboot` command and physical `screen off` require the FreeKiosk app to be set as **Device Owner**.
- **Updates**: If you are upgrading from a very old version and see duplicate entities, please remove the integration and add it again to clean up the entity registry.

## 📄 License
This project is licensed under the MIT License.
