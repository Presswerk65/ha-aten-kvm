# ATEN KVM RS-232 for Home Assistant

<img src="custom_components/aten_kvm/brand/icon.png" alt="ATEN" width="128">

Home Assistant custom integration for switching compatible ATEN KVMs over RS-232. It works with local serial ports and Home Assistant Connect AUX-2 serial proxies.

The integration supports two-input KVMs that accept ATEN's `open`, `sw i01` / `sw i02`, and `close` commands and confirm them with `Command OK`. The CS1942DP and CS1944DP are documented examples of this command set. Other models must support the same commands and serial settings; the integration does not detect or query the KVM model.

## Features

- Select between Computer 1 and Computer 2
- Uses the Home Assistant serial-port selector, including AUX-2 ports
- Uses the documented ATEN command acknowledgements
- Shows the last port selected through Home Assistant

The documented RS-232 command set does not include a command to query the active port. The selector therefore cannot detect changes made using front-panel buttons or hotkeys; its state is the last selection sent by Home Assistant.

## Requirements

- Home Assistant 2026.9 or later
- Compatible two-input ATEN KVM connected to a reachable RS-232 serial port
- For Connect AUX-2: Home Assistant Connect AUX-2 configured in ESPHome, and an RS-232 cable from AUX-2 Port 1 or Port 2 to the KVM

The documented CS1942DP/CS1944DP command set uses `19200` baud, `8` data bits, no parity, `1` stop bit, and no flow control. Confirm the serial settings for other compatible models. AUX-2 uses a 3.5 mm TRS serial connector; use the correct adapter cable for the KVM and never connect an RS-232 jack to the AUX-2 audio output. If communication fails, try the other TX/RX switch position for the AUX-2 port.

## Installation

### HACS custom repository

1. In HACS, open **Integrations** and choose **Custom repositories**.
2. Add `https://github.com/Presswerk65/ha-aten-kvm` with category **Integration**.
3. Install **ATEN KVM** and restart Home Assistant.
4. Add the integration from **Settings > Devices & services** and choose the serial port connected to the KVM.

The repository must be created and pushed to GitHub before this URL can be installed.

## Entities

- `select.aten_kvm_active_computer`

## RS-232 protocol

ATEN's compatible two-input command set uses `open` to enable serial control, `sw i01` / `sw i02` to switch input, and `close` to end serial control. Commands end with CR/LF and successful commands return `Command OK`. This integration opens the serial-control link only while executing an action, preserving front-panel and hotkey control between actions.

## Troubleshooting

If setup fails with "Failed to connect", the Home Assistant log contains the reason. For full serial traces, enable debug logging:

```yaml
logger:
  logs:
    custom_components.aten_kvm: debug
```

- `No reply from the KVM` – nothing was received: check the cable, the TX/RX switch position on AUX-2 (or use a null-modem adapter), and the baud rate.
- `did not confirm ... (received b'...')` – data arrived but no `Command OK`; garbled bytes usually indicate a wrong baud rate or serial settings.

## Development and release

Run the protocol tests with `pytest -q`. Tags named `vX.Y.Z` are published as GitHub Releases by the included workflow. HACS discovers this repository after it is added as a custom repository; listing it in the default HACS store requires a separate HACS default integration submission.

## References

- [ATEN logo](https://www.aten.com/file/template/1/images/logo_white.png)
- [ATEN CS1942DP / CS1944DP RS-232 command reference](https://www.42u.com/pdf/cs1942dp-cs1944dp_rs232_um_w_2018_04_13.pdf)
- [Home Assistant Connect AUX-2 serial control](https://support.nabucasa.com/hc/en-us/articles/40528797748125-Controlling-devices-over-serial-RS-232)