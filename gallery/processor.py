import gc
import logging

from PIL import Image, ImageEnhance, ImageOps

from . import config

logger = logging.getLogger(__name__)


def load_for_panel(path):
    """Load a source image and prepare it for the 6-colour 400x600 panel.

    - Always targets portrait 400x600, regardless of source aspect ratio.
      Landscape sources get centre-cropped to fill the portrait frame
      rather than being auto-rotated sideways.
    - Uses ImageOps.fit (crop-to-fill) rather than letterboxing, since
      white/black bars look bad against the panel's 6-colour palette.
    - Boosts saturation and contrast slightly before quantization: the
      6-colour palette loses subtlety, so mid-tones need to be pushed
      toward the extremes to read clearly on e-ink.
    - Everything happens on a small, closed scope so PIL buffers are
      freed (via explicit del + gc.collect) before the caller pushes the
      final frame to the panel — this matters on a Pi 3B's ~900MB RAM.
    """
    with Image.open(path) as src:
        src.load()
        img = src.convert("RGB")

    target = (config.PANEL_WIDTH, config.PANEL_HEIGHT)  # 400x600 portrait, always

    fitted = ImageOps.fit(img, target, method=Image.LANCZOS)
    del img

    fitted = ImageEnhance.Color(fitted).enhance(1.35)
    fitted = ImageEnhance.Contrast(fitted).enhance(1.15)

    gc.collect()
    return fitted
