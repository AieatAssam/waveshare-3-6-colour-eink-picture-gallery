# Waveshare 3.6" Colour E-Paper Picture Gallery

A small daemon that rotates famous public-domain paintings (Van Gogh, Hokusai,
Klimt, Monet, Munch, Gauguin, Rousseau...) on a **Waveshare 3.6inch e-Paper
HAT+ (E)** colour display — a 600x400 6-colour (black/white/yellow/red/blue/
green) e-ink panel using the E Ink Spectra 6 (E6) film.

Images are fetched from Wikimedia Commons, cached locally, cropped/enhanced
for the panel's colour gamut, and shown in a shuffled rotation that survives
reboots. Runs as a `systemd` service.

Works on any single-board computer supported by the Waveshare driver
(Raspberry Pi Zero 2 W / 3 / 4 / 5, Jetson Nano, etc.).

## Hardware

- [Waveshare 3.6inch e-Paper HAT+ (E)](https://www.waveshare.com/3.6inch-e-paper-hat-plus-e.htm) — product page
- [3.6inch e-Paper HAT+ (E) Manual](https://www.waveshare.com/wiki/3.6inch_e-Paper_HAT+_(E)_Manual) — official wiki: wiring, jumper config, working principle, demo code
- Any Raspberry Pi (or other board on the wiki's compatibility list) with a 40-pin GPIO header and SPI enabled

## Repo layout

```
gallery/            application code (fetch, process, display, main loop)
lib/waveshare_epd/   vendored Waveshare epd3in6e driver (Python side only)
systemd/             unit file for running as a service
install.sh           installs + enables the systemd service
requirements.txt     python dependencies
```

## Getting started

### 1. Enable SPI

```bash
sudo raspi-config
# Interface Options -> SPI -> Enable
sudo reboot
```

### 2. Install system prerequisites

Follow the **"Working With Raspberry Pi" / hardware & BCM2835 / lgpio
prerequisites** section on the [official wiki manual](https://www.waveshare.com/wiki/3.6inch_e-Paper_HAT+_(E)_Manual)
for your OS — it covers installing the SPI/GPIO support libraries for your
platform. On a modern Raspberry Pi OS (Bookworm/Trixie) this is typically:

```bash
sudo apt update
sudo apt install -y python3-pip python3-venv python3-pil git
```

This project's driver talks to the panel through `spidev` + `gpiozero`
(no compiled `.so` library is needed on Raspberry Pi — that's only required
for the Jetson Nano / other non-RPi boards the vendored driver also
supports; if you're on one of those, grab the matching prebuilt library from
the [Waveshare demo code](https://www.waveshare.com/wiki/3.6inch_e-Paper_HAT+_(E)_Manual)
and drop it in `lib/waveshare_epd/`).

### 3. Clone and set up a virtualenv

```bash
git clone https://github.com/<your-user>/waveshare-3-6-colour-eink-picture-gallery.git
cd waveshare-3-6-colour-eink-picture-gallery
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Wire up the panel

Connect the HAT+ to the 40-pin header per the wiki's wiring diagram (or plug
it directly onto a Raspberry Pi's GPIO header if using the HAT+ standard
driver board). Default pins used by this driver (BCM numbering):

| Signal | BCM pin |
|--------|---------|
| RST    | 17      |
| DC     | 25      |
| CS     | 8       |
| BUSY   | 24      |
| PWR    | 18      |
| MOSI   | 10      |
| SCLK   | 11      |

### 5. Run it

```bash
python3 -m gallery.main
```

First run prefetches all configured paintings into `cache/` (a few MB), then
displays one, sleeps the panel, and rotates every `ROTATE_SECONDS` (default
4 hours — kept conservative since e-ink panels have a finite full-refresh
lifetime).

### 6. Install as a systemd service (optional, recommended)

```bash
./install.sh
```

This copies `systemd/eink-gallery.service` to `/etc/systemd/system/`,
enables it, and starts it. Logs go to `logs/gallery.log` (rotated) and to
`journalctl -u eink-gallery -f`.

## Panel safety: deep sleep between refreshes

E-ink panels can be damaged if left powered with an image held on-screen
without refreshing — the diaphragm can take permanent damage from prolonged
high-voltage state. Per the [official wiki](https://www.waveshare.com/wiki/3.6inch_e-Paper_HAT+_(E)_Manual):

- Minimum refresh interval: 180s
- Panel must be refreshed at least once every 24h, or put into sleep/power-off
- Once asleep, the panel ignores incoming image data until re-initialized

This code already handles it correctly, no extra setup needed:

- `gallery/epaper.py`'s `Panel.show()` wakes (`init()`), displays, and the
  main loop calls `Panel.sleep()` right after every display — which sends
  the panel's `DEEP_SLEEP` command (`epd3in6e.py`'s `sleep()`, opcode
  `0x07`), not just a software idle state
- `sleep()` also runs in a `finally` block in `gallery/main.py`, so the
  panel is put to sleep even on crash or `SIGTERM`/`SIGINT`
- Default `ROTATE_SECONDS = 4 * 60 * 60` (4h) sits well inside the
  180s–24h safe window; don't set it below 180s

Other wiki cautions worth knowing: the FPC ribbon cable is fragile (don't
bend it toward the panel face or repeatedly flex it), the panel runs at
3.3V (level-shift if driving from 5V), and if unused for a long time it
should be whitened (`Clear()`) and stored per the datasheet.

## Configuration

Edit `gallery/config.py`:

- `PAINTINGS` — list of `{title, artist, file}` entries; `file` is the
  Wikimedia Commons filename, fetched via `Special:FilePath`
- `ROTATE_SECONDS` — time between panel refreshes
- `FETCH_WIDTH` — thumbnail width requested from Commons
- `PANEL_WIDTH` / `PANEL_HEIGHT` — set for the 400x600 portrait panel; change
  if you adapt this for a different Waveshare panel size

## Credits / license

App code is MIT licensed (see `LICENSE`). `lib/waveshare_epd/` vendors
Waveshare's own MIT-licensed `epd3in6e` Python driver. Painting images are
fetched at runtime from Wikimedia Commons (public domain works).
