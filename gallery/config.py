from .paintings import PAINTINGS  # noqa: F401  (the rotation, see that file)

# Wikimedia Commons Special:FilePath gives stable direct URLs.
COMMONS_BASE = "https://commons.wikimedia.org/wiki/Special:FilePath/"

# Width requested from the Commons thumbnailer, which only serves standard sizes
# (..., 500, 960, 1280, 1920, ...). 960 is plenty for a 400x600 panel and keeps
# decoding cheap on a Pi 3B.
FETCH_WIDTH = 960

# --- Runtime settings -------------------------------------------------

# Seconds between rotations. E-ink panels have a finite full-refresh
# lifetime, so this defaults to a conservative interval rather than
# something aggressive like every few minutes.
ROTATE_SECONDS = 4 * 60 * 60  # 4 hours

# Panel is 400 (w) x 600 (h) in portrait. Other shapes are cropped to fit.
PANEL_WIDTH = 400
PANEL_HEIGHT = 600

# What the six inks really look like, measured on a Spectra 6 panel by the
# esp32-photoframe project (docs/MEASURED_PALETTE.md in aitjcize/esp32-photoframe).
# Panels vary a little, so adjust these if colours look off on yours.
INKS = {
    "black": (2, 2, 2),
    "white": (179, 182, 171),
    "yellow": (201, 184, 0),
    "red": (117, 10, 0),
    "blue": (0, 47, 107),
    "green": (33, 69, 40),
}

# Boost applied before converting to the six inks. 1.0 leaves the painting as is.
SATURATION = 1.5
CONTRAST = 1.1

CACHE_DIR = "cache"
LOG_DIR = "logs"
STATE_FILE = "cache/state.json"

HTTP_USER_AGENT = "EinkGalleryBot/1.1 (Raspberry Pi picture frame)"
HTTP_TIMEOUT = 30

# Pause between downloads, so that Wikimedia does not rate-limit us.
PREFETCH_PAUSE_SECONDS = 5

# How long to wait before trying again when no painting could be loaded.
RETRY_SECONDS = 5 * 60
