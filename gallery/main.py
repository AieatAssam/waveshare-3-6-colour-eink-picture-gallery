import gc
import json
import logging
import logging.handlers
import os
import random
import signal
import sys
import time

BASE_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
LIB_DIR = os.path.join(BASE_DIR, "lib")
if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)

from gallery import config, fetcher, processor  # noqa: E402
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


def load_state(state_path):
    try:
        with open(state_path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"order": [], "pos": 0}


def save_state(state_path, state):
    os.makedirs(os.path.dirname(state_path), exist_ok=True)
    tmp = state_path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f)
    os.replace(tmp, state_path)


def next_painting(state, count):
    """Shuffled rotation that avoids repeats until every painting has been
    shown once, persisted across restarts so a reboot doesn't reset to
    painting #0 every time."""
    if not state["order"] or state["pos"] >= len(state["order"]):
        order = list(range(count))
        random.shuffle(order)
        state["order"] = order
        state["pos"] = 0
    idx = state["order"][state["pos"]]
    state["pos"] += 1
    return idx


class Stop(Exception):
    pass


def _signal_handler(signum, frame):
    raise Stop()


def main():
    setup_logging()
    signal.signal(signal.SIGTERM, _signal_handler)
    signal.signal(signal.SIGINT, _signal_handler)

    cache_dir = os.path.join(BASE_DIR, config.CACHE_DIR)
    state_path = os.path.join(BASE_DIR, config.STATE_FILE)

    logger.info("Prefetching painting cache (%d configured)", len(config.PAINTINGS))
    available, failed = fetcher.prefetch_all(cache_dir, config.PAINTINGS)
    if failed:
        logger.warning("%d painting(s) failed to fetch and will be skipped: %s",
                        len(failed), [p["title"] for p in failed])
    if not available:
        logger.error("No paintings available (cache empty, all downloads failed). Exiting.")
        return 1

    state = load_state(state_path)

    panel = Panel()
    try:
        while True:
            idx = next_painting(state, len(available))
            painting = available[idx]
            save_state(state_path, state)

            try:
                path = fetcher.ensure_local(cache_dir, painting)
                image = processor.load_for_panel(path)
                logger.info("Displaying %r by %s", painting["title"], painting["artist"])
                panel.wake()
                panel.show(image)
                del image
                gc.collect()
                panel.sleep()
            except Stop:
                raise
            except Exception:
                logger.exception("Failed to display %r, skipping this cycle", painting["title"])

            try:
                time.sleep(config.ROTATE_SECONDS)
            except Stop:
                raise
    except Stop:
        logger.info("Received stop signal, sleeping panel and exiting")
    finally:
        panel.sleep()

    return 0


if __name__ == "__main__":
    sys.exit(main())
