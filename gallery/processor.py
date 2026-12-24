import logging
import math

from PIL import Image, ImageEnhance, ImageOps

from . import config

logger = logging.getLogger(__name__)

# The colour the driver expects for each ink, in the order of config.INKS.
DRIVER_COLOURS = {
    "black": (0, 0, 0),
    "white": (255, 255, 255),
    "yellow": (255, 255, 0),
    "red": (255, 0, 0),
    "blue": (0, 0, 255),
    "green": (0, 255, 0),
}


def load_for_panel(path, center=None):
    """Load a source image and prepare it for the 6-colour 400x600 panel.

    - Always targets portrait 400x600. Other shapes are cropped to fill the
      frame, around `center`, rather than letterboxed.
    - Boosts saturation and contrast a little, because the inks are muted.
    - Returns an image made only of the driver's six pure colours, so the
      driver's own conversion passes it through unchanged.
    """
    with Image.open(path) as src:
        # Lets the JPEG decoder shrink large files while reading (less RAM).
        src.draft("RGB", (config.PANEL_WIDTH, config.PANEL_HEIGHT))
        img = src.convert("RGB")

    fitted = ImageOps.fit(
        img,
        (config.PANEL_WIDTH, config.PANEL_HEIGHT),
        method=Image.LANCZOS,
        centering=center or (0.5, 0.5),
    )
    del img

    fitted = ImageEnhance.Color(fitted).enhance(config.SATURATION)
    fitted = ImageEnhance.Contrast(fitted).enhance(config.CONTRAST)
    return dither(fitted)


def _to_linear(value):
    """sRGB channel (0-255) to linear light (0-1)."""
    c = value / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def dither(img):
    """Floyd-Steinberg dithering using what the inks really look like.

    The driver's own dithering assumes pure screen colours (red is 255,0,0),
    but the inks are much darker, so its result looks pale and grey. This
    mixes the measured ink colours instead, and does so in linear light, which
    is how the eye blends neighbouring dots.

    Plain Python, to avoid needing numpy on the device. It takes several
    seconds on a small board, which is fine because the panel is asleep.
    """
    linear = [_to_linear(v) for v in range(256)]
    # Square root is a cheap stand-in for how the eye perceives brightness.
    root = [math.sqrt(i / 1023) for i in range(1024)]

    # Ink colours relative to the panel's white, as the eye adapts to it.
    white = [_to_linear(v) for v in config.INKS["white"]]
    inks = []
    for name, rgb in config.INKS.items():
        r, g, b = (min(1.0, _to_linear(v) / w) for v, w in zip(rgb, white))
        inks.append((math.sqrt(r), math.sqrt(g), math.sqrt(b), r, g, b,
                     bytes(DRIVER_COLOURS[name])))

    width, height = img.size
    pixels = img.tobytes()
    out = bytearray(len(pixels))
    # Error carried into this row and the next: r, g, b per pixel, with one
    # spare pixel at each end.
    row = [0.0] * (3 * (width + 2))

    for y in range(height):
        below = [0.0] * (3 * (width + 2))
        # Alternate direction on each row to avoid visible diagonal streaks.
        step = -3 if y % 2 else 3
        columns = range(width - 1, -1, -1) if y % 2 else range(width)
        for x in columns:
            p = 3 * (y * width + x)
            e = 3 * (x + 1)
            r = min(1.0, max(0.0, linear[pixels[p]] + row[e]))
            g = min(1.0, max(0.0, linear[pixels[p + 1]] + row[e + 1]))
            b = min(1.0, max(0.0, linear[pixels[p + 2]] + row[e + 2]))
            sr, sg, sb = root[int(r * 1023)], root[int(g * 1023)], root[int(b * 1023)]

            best = 100.0
            for ink in inks:
                dr, dg, db = sr - ink[0], sg - ink[1], sb - ink[2]
                distance = 2 * dr * dr + 4 * dg * dg + 3 * db * db
                if distance < best:
                    best = distance
                    nearest = ink
            out[p:p + 3] = nearest[6]

            for channel, error in enumerate((r - nearest[3], g - nearest[4], b - nearest[5])):
                error /= 16
                i = e + channel
                row[i + step] += error * 7
                below[i - step] += error * 3
                below[i] += error * 5
                below[i + step] += error
        row = below

    return Image.frombytes("RGB", (width, height), bytes(out))
