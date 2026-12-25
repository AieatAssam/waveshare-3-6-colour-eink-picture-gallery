import gc
import logging
import logging.handlers
import os
import signal
import sys
import time

BASE_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
LIB_DIR = os.path.join(BASE_DIR, "lib")
if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)

from gallery import config, fetcher, processor, rotation  # noqa: E402
from gallery.epaper import Panel  # noqa: E402

logger = logging.getLogger("gallery")


def setup_logging():
    log_dir = os.path.join(BASE_DIR, config.LOG_DIR)
    os.makedirs(log_dir, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, "gallery.log"), maxBytes=1_000_000, backupCount=2
    )
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    handler.setFormatter(fmt)
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)
    root.addHandler(logging.StreamHandler(sys.stdout))


_stopping = False


def _signal_handler(signum, frame):
    # Only set a flag: a refresh that is under way finishes and the panel is
    # put to sleep, instead of being interrupted halfway.
    global _stopping
    _stopping = True


def wait(seconds):
    """Sleep for `seconds`, returning early once a stop signal arrives."""
    deadline = time.monotonic() + seconds
    while not _stopping:
        left = deadline - time.monotonic()
        if left <= 0:
            return
        time.sleep(min(1, left))


def prepare_next(cache_dir, state_path, state, paintings):
    """Return (painting, image) for the next painting that can be loaded, or
    None if none can. Never touches the panel, so failures here are cheap."""
    by_file = {p["file"]: p for p in paintings}
    for _ in range(len(by_file)):
        if _stopping:
            return None
        painting = by_file[rotation.next_file(state, list(by_file))]
        rotation.save(state_path, state)
        path = None
        try:
            path = fetcher.ensure_local(cache_dir, painting)
            return painting, processor.load_for_panel(path, painting.get("center"))
        except Exception:
            logger.exception("Cannot prepare %r, trying the next one", painting["title"])
            if path and os.path.exists(path):
                os.remove(path)  # likely a damaged download; fetch it again next time
    return None


def main():
    setup_logging()
    signal.signal(signal.SIGTERM, _signal_handler)
    signal.signal(signal.SIGINT, _signal_handler)

    cache_dir = os.path.join(BASE_DIR, config.CACHE_DIR)
    state_path = os.path.join(BASE_DIR, config.STATE_FILE)
    state = rotation.load(state_path)
    panel = Panel()
    warmed = False

    while not _stopping:
        ready = prepare_next(cache_dir, state_path, state, config.PAINTINGS)
        if ready is None:
            if not _stopping:
                logger.error("No painting could be loaded, retrying in %ds", config.RETRY_SECONDS)
            wait(config.RETRY_SECONDS)
            continue

        if _stopping:
            break

        painting, image = ready
        try:
            logger.info("Displaying %r by %s", painting["title"], painting["artist"])
            panel.show(image)
        except Exception:
            logger.exception("Failed to display %r", painting["title"])
        finally:
            # Always power the panel down, or it can be permanently damaged.
            try:
                panel.sleep()
            except Exception:
                logger.exception("Panel did not go to sleep cleanly")
        del ready, image
        gc.collect()

        started = time.monotonic()
        if not warmed:
            # Done after the first picture is up, so a fresh install shows
            # something straight away.
            fetcher.prefetch_all(cache_dir, config.PAINTINGS, wait, lambda: _stopping)
            warmed = True
        wait(config.ROTATE_SECONDS - (time.monotonic() - started))

    logger.info("Received stop signal, exiting with the panel asleep")
    return 0


if __name__ == "__main__":
    sys.exit(main())
