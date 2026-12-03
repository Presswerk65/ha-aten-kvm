# ATEN CS1942DP for Home Assistant

Home Assistant custom integration for switching the ATEN CS1942DP dual-display KVM over RS-232. It works with local serial ports and Home Assistant Connect AUX-2 serial proxies.

## Features

- Select between Computer 1 and Computer 2
- Uses the Home Assistant serial-port selector, including AUX-2 ports
- Uses the documented ATEN command acknowledgements
- Shows the last port selected through Home Assistant

The CS1942DP RS-232 command set documented by ATEN does not include a command to query the active port. The selector therefore cannot detect changes made using the front-panel buttons or hotkeys; its state is the last selection sent by Home Assistant.

## Requirements

- Home Assistant 2026.9 or later
- ATEN CS1942DP connected to a reachable RS-232 serial port
- For Connect AUX-2: Home Assistant Connect AUX-2 configured in ESPHome, and an RS-232 cable from AUX-2 Port 1 or Port 2 to the KVM

The CS1942DP expects `19200` baud, `8` data bits, no parity, `1` stop bit, and no flow control. AUX-2 uses a 3.5 mm TRS serial connector; use the correct adapter cable for the KVM and never connect an RS-232 jack to the AUX-2 audio output. If communication fails, try the other TX/RX switch position for the AUX-2 port.

## Installation

### HACS custom repository

1. In HACS, open **Integrations** and choose **Custom repositories**.
2. Add `https://github.com/Presswerk65/ha-aten-cs1942dp` with category **Integration**.
3. Install **ATEN CS1942DP KVM** and restart Home Assistant.
4. Add the integration from **Settings > Devices & services** and choose the serial port connected to the KVM.

The repository must be created and pushed to GitHub before this URL can be installed.

## Entities

- `select.aten_cs1942dp_active_computer`

## RS-232 protocol

ATEN documents `open` to enable serial control, `sw i01` / `sw i02` to switch input, and `close` to end serial control. Commands end with CR/LF and successful commands return `Command OK`. This integration opens the serial-control link only while executing an action, preserving front-panel and hotkey control between actions.

## Development and release

Run the protocol tests with `pytest -q`. Tags named `vX.Y.Z` are published as GitHub Releases by the included workflow. HACS discovers this repository after it is added as a custom repository; listing it in the default HACS store requires a separate HACS default integration submission.

## References

- [ATEN CS1942DP / CS1944DP RS-232 Commands](https://www.42u.com/pdf/cs1942dp-cs1944dp_rs232_um_w_2018_04_13.pdf)
- [Home Assistant Connect AUX-2 serial control](https://support.nabucasa.com/hc/en-us/articles/40528797748125-Controlling-devices-over-serial-RS-232)