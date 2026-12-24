"""Run with: python -m pytest tests   (needs pytest; no panel required)"""
import json
import os
import random
import sys
import types

import pytest
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "lib")]

from gallery import config, fetcher, main, processor, rotation  # noqa: E402


class FakeBoard(types.ModuleType):
    """Stands in for waveshare_epd.epdconfig and tracks the panel's power."""

    RST_PIN, DC_PIN, CS_PIN, BUSY_PIN = 17, 25, 8, 24

    def __init__(self):
        super().__init__("waveshare_epd.epdconfig")
        self.power = False
        self.busy = False
        self.fail_on = None
        self.sent = []
        self.frame = None

    def module_init(self):
        self.power = True
        return 0

    def module_exit(self):
        self.power = False

    def digital_write(self, pin, value):
        pass

    def digital_read(self, pin):
        return 0 if self.busy else 1

    def delay_ms(self, ms):
        pass

    def spi_writebyte(self, data):
        self.sent += data
        if self.fail_on in data:
            raise OSError("SPI failed")

    def spi_writebyte2(self, data):
        self.frame = data


@pytest.fixture
def board(monkeypatch):
    import waveshare_epd

    fake = FakeBoard()
    monkeypatch.setitem(sys.modules, "waveshare_epd.epdconfig", fake)
    monkeypatch.setattr(waveshare_epd, "epdconfig", fake, raising=False)
    monkeypatch.delitem(sys.modules, "waveshare_epd.epd3in6e", raising=False)
    monkeypatch.delattr(waveshare_epd, "epd3in6e", raising=False)
    return fake


@pytest.fixture
def app(board, monkeypatch, tmp_path):
    """The main loop with two local paintings, stopping at the first long wait."""
    monkeypatch.setattr(main, "BASE_DIR", str(tmp_path))
    monkeypatch.setattr(main, "setup_logging", lambda: None)
    monkeypatch.setattr(main.signal, "signal", lambda *a: None)
    monkeypatch.setattr(main, "_stopping", False)
    paintings = [{"title": n, "artist": n, "file": n} for n in ("a", "b")]
    monkeypatch.setattr(config, "PAINTINGS", paintings)
    cache = tmp_path / "cache"
    cache.mkdir()
    for painting in paintings:
        path = fetcher._cache_path(str(cache), painting)
        Image.new("RGB", (40, 60), (200, 40, 30)).save(path, "JPEG")

    # Slow, and covered by its own tests below.
    monkeypatch.setattr(processor, "dither", lambda image: image)

    waits = []

    def wait(seconds):
        waits.append((seconds, board.power))
        main._stopping = True

    monkeypatch.setattr(main, "wait", wait)
    return types.SimpleNamespace(board=board, waits=waits, cache=cache)


# --- Panel safety ----------------------------------------------------------

def test_shows_a_picture_then_powers_down(app):
    assert main.main() == 0
    assert len(app.board.frame) == 400 * 600 / 2
    assert app.board.sent[-2:] == [0x07, 0xA5]
    assert app.waits and not app.waits[0][1]


@pytest.mark.parametrize("command", [0xAA, 0x12, 0x07])  # init, refresh, sleep
def test_powers_down_when_a_step_fails(app, command):
    app.board.fail_on = command
    assert main.main() == 0
    assert app.waits and not app.waits[0][1]


def test_powers_down_when_panel_stays_busy(app, monkeypatch):
    from waveshare_epd import epd3in6e

    monkeypatch.setattr(epd3in6e, "BUSY_TIMEOUT", 0.05)
    app.board.busy = True
    assert main.main() == 0
    assert app.waits and not app.waits[0][1]


def test_stop_while_preparing_does_not_wake_the_panel(app, monkeypatch):
    prepare = main.prepare_next

    def stop_meanwhile(*args):
        ready = prepare(*args)
        main._stopping = True
        return ready

    monkeypatch.setattr(main, "prepare_next", stop_meanwhile)
    assert main.main() == 0
    assert app.board.sent == [] and not app.board.power


def test_nothing_loadable_waits_without_waking_the_panel(app, monkeypatch):
    def offline(*args):
        raise OSError("offline")

    monkeypatch.setattr(fetcher, "ensure_local", offline)
    assert main.main() == 0
    assert app.waits == [(config.RETRY_SECONDS, False)]
    assert app.board.sent == []


def test_damaged_download_is_skipped_and_removed(app):
    bad = fetcher._cache_path(str(app.cache), config.PAINTINGS[0])
    with open(bad, "w") as f:
        f.write("not an image")
    rotation.save(str(app.cache / "state.json"), {"queue": ["a", "b"], "known": ["a", "b"]})
    assert main.main() == 0
    assert app.board.frame and not os.path.exists(bad)


# --- Rotation --------------------------------------------------------------

def test_shows_everything_once_before_repeating():
    state = {"queue": [], "known": []}
    files = [str(i) for i in range(13)]
    for _ in range(3):
        assert sorted(rotation.next_file(state, files) for _ in files) == sorted(files)


def test_survives_removed_and_added_paintings():
    random.seed(1)
    state = {"queue": [], "known": []}
    rotation.next_file(state, list("abcdef"))
    left = set(state["queue"]) - {"b"}
    files = list("acdefXY")
    shown = [rotation.next_file(state, files) for _ in range(len(left) + 2)]
    assert set(shown) == left | {"X", "Y"}


@pytest.mark.parametrize("text", ['{"order": [12, 3], "pos": 1}', "[]", "{", "null"])
def test_old_or_damaged_state_starts_fresh(tmp_path, text):
    path = tmp_path / "state.json"
    path.write_text(text)
    state = rotation.load(str(path))
    assert rotation.next_file(state, ["a", "b"]) in ("a", "b")
    rotation.save(str(path), state)
    assert rotation.load(str(path)) == state == json.loads(path.read_text())


# --- Colours ---------------------------------------------------------------

def test_driver_receives_exactly_the_chosen_inks(board):
    from waveshare_epd import epd3in6e

    source = Image.effect_mandelbrot((400, 600), (-2, -1.5, 1, 1.5), 50)
    image = processor.dither(Image.merge("RGB", (source, source.rotate(180), source)))
    code = {(0, 0, 0): 0, (255, 255, 255): 1, (255, 255, 0): 2,
            (255, 0, 0): 3, (0, 0, 255): 5, (0, 255, 0): 6}
    raw = image.tobytes()
    expected = [code[tuple(raw[i:i + 3])] for i in range(0, len(raw), 3)]
    packed = epd3in6e.EPD().getbuffer(image)
    assert [n for byte in packed for n in (byte >> 4, byte & 15)] == expected


@pytest.mark.parametrize("name", list(config.INKS))
def test_a_pure_ink_colour_stays_that_ink(name):
    white = [processor._to_linear(v) for v in config.INKS["white"]]
    relative = [min(1, processor._to_linear(v) / w) for v, w in zip(config.INKS[name], white)]
    srgb = tuple(round(255 * (v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
                 for v in relative)
    colours = processor.dither(Image.new("RGB", (20, 20), srgb)).getcolors()
    assert max(colours) == (max(colours)[0], processor.DRIVER_COLOURS[name])
    assert max(colours)[0] >= 380


# --- Downloads -------------------------------------------------------------

def test_prefetch_removes_only_unused_downloads(tmp_path):
    used = {"title": "a", "artist": "a", "file": "a"}
    keep = os.path.basename(fetcher._cache_path(str(tmp_path), used))
    for name in (keep, "0123456789abcdef.jpg", "holiday.jpg", "state.json"):
        (tmp_path / name).write_text("x")
    fetcher.prefetch_all(str(tmp_path), [used], lambda s: None, lambda: False)
    assert sorted(os.listdir(tmp_path)) == sorted([keep, "holiday.jpg", "state.json"])


def test_config_has_no_duplicate_paintings():
    files = [p["file"] for p in config.PAINTINGS]
    assert len(files) == len(set(files))
