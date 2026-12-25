import gc
import logging

logger = logging.getLogger(__name__)


class Panel:
    """Thin wrapper around the Waveshare epd3in6e driver.

    Keeps hardware init/sleep lifecycle in one place so main.py doesn't
    need to know driver internals, and so we always put the panel back
    to deep sleep (low power, protects the panel) even on error paths.
    """

    def __init__(self):
        from waveshare_epd import epd3in6e

        self._module = epd3in6e
        self.epd = epd3in6e.EPD()
        self.width = self.epd.width
        self.height = self.epd.height
        self._powered = False

    def wake(self):
        # init() powers the panel on before it can fail, so mark it as needing
        # sleep() first.
        self._powered = True
        if self.epd.init() != 0:
            raise RuntimeError("EPD init failed (check SPI wiring/enable)")

    def show(self, image):
        if not self._powered:
            self.wake()
        buf = self.epd.getbuffer(image)
        self.epd.display(buf)
        del buf
        gc.collect()

    def clear(self):
        if not self._powered:
            self.wake()
        self.epd.Clear()

    def sleep(self):
        if self._powered:
            try:
                self.epd.sleep()
            finally:
                self._powered = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.sleep()
