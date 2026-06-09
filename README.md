# Online Digital Photo Frame (FYP)

A Raspberry Pi e-ink picture frame with a local Web UI. This project combines:

- **[eInkFrame](https://github.com/EnriqueNeyra/eInkFrame)** — hardware target, Raspberry Pi OS setup, 800×480 image processing
- **[pyePaper](https://github.com/EnriqueNeyra/pyePaper)** — Flask Web UI (upload, slideshow, reset, QR on boot)
- **[Waveshare e-Paper](https://github.com/waveshare/e-Paper)** — `epd7in3e` driver for the 7.3" E6 panel

## Hardware

| Item | Notes |
|------|--------|
| Raspberry Pi | Pi Zero 2 W or newer; **Raspberry Pi OS with desktop** (32/64-bit). Lite is not tested. |
| Display | [7.3" e-Paper HAT (E)](https://www.waveshare.com/7.3inch-e-paper-hat-e.htm?sku=27875) — E Ink Spectra 6 (E6), 800×480 |
| Driver board | Waveshare e-Paper Driver HAT (included with HAT kit) |

This build uses **`epd7in3e`**, not the 7-color **F** panel driver from stock eInkFrame.

## Features

- Upload JPG/PNG via browser on your LAN (`http://<pi-ip>:5000`)
- QR code shown on the panel at boot for quick access
- Start slideshow, reset panel, delete images, preview one image
- Default slide interval: 600 seconds (configurable in `display_service.py`)

SD card hot-plug workflow from upstream eInkFrame is **disabled**; see [`legacy/`](legacy/) for reference scripts.

## Setup on the Pi

1. Flash [Raspberry Pi OS](https://www.raspberrypi.com/documentation/computers/getting-started.html) (recommended to use Raspberry Pi Connect or refer to [this setup guide](https://www.youtube.com/watch?v=gTqhIItQHSk&t=696s) for better explanation) and connect to Wi‑Fi.
2. Copy or clone this project to the Pi, e.g. `/home/pi/FYPv5` (use Raspberry Pi Connect and connect to the Raspberry Pi via Remote Shell).
3. Install:

```bash
git clone https://github.com/chong2200/FYPv5.git
cd FYPv5
sudo bash setup.sh
```

4. Reboot when prompted.
5. After boot, scan the QR on the display or open `http://raspberrypi.local:5000` (or `http://<pi-ip>:5000`).
6. Upload images, then press **Start**.

### Manual service control

```bash
sudo systemctl start epaper.service
sudo systemctl status epaper.service
sudo journalctl -u epaper.service -f
```

## Project layout

| Path | Purpose |
|------|---------|
| `web_server.py` | Flask app and systemd entry point |
| `display_service.py` | E-paper driver, slideshow thread, QR |
| `image_converter.py` | Resize/crop/enhance to 800×480 |
| `lib/waveshare_epd/` | Waveshare `epd7in3e` + `epdconfig` |
| `templates/index.html` | Web UI |
| `pic/` | Uploaded images (gitignored) |
| `messages/` | Status images for empty library |
| `legacy/` | Unused SD-card scripts from eInkFrame |

## Pi test checklist

1. **Driver sanity** — From [Waveshare e-Paper](https://github.com/waveshare/e-Paper), run `epd_7in3e_test.py` on the Pi before this app.
2. **SPI** — Confirm SPI is enabled (`ls /dev/spidev*`).
3. **Web UI** — Upload a photo; confirm thumbnail appears.
4. **Display** — Start slideshow; allow ~25 s per full refresh on E6 panel.
5. **QR** — Reboot; confirm QR points to `http://<pi-ip>:5000`.

### Troubleshooting

- **Wrong colors / washed out** — You may have the F (7-color) panel; this repo expects HAT **(E)** and `epd7in3e`.
- **e-Paper busy hang** — Check wiring and [Waveshare issue #392](https://github.com/waveshareteam/e-Paper/issues/392); verify `lib/waveshare_epd/epdconfig.py` pin map for your HAT.
- **Refresh too fast** — Waveshare recommends ≥180 s between refreshes; default here is 600 s.

## Development (off-Pi)

```bash
pip install -r requirements.txt
# Display calls require Raspberry Pi hardware; web UI can be run for template checks only.
```

## Attribution

- Enrique Neyra — [eInkFrame](https://github.com/EnriqueNeyra/eInkFrame), [pyePaper](https://github.com/EnriqueNeyra/pyePaper)
- Waveshare — e-Paper Python drivers

## License

Follow licenses of the upstream projects for `lib/waveshare_epd` and any retained eInkFrame/pyePaper code.
