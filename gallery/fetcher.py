import hashlib
import logging
import os
import re
import urllib.parse

import requests

from . import config

logger = logging.getLogger(__name__)


def _cache_path(cache_dir, painting):
    digest = hashlib.sha1(painting["file"].encode("utf-8")).hexdigest()[:16]
    return os.path.join(cache_dir, f"{digest}-{_width(painting)}.jpg")


def _width(painting):
    return painting.get("width", config.FETCH_WIDTH)


def ensure_local(cache_dir, painting):
    """Return local path to painting, downloading it if not already cached.

    Streams to disk instead of buffering in memory, and never re-downloads
    a file that's already cached — this is what keeps repeat rotations
    fast and keeps us from hammering Wikimedia.
    """
    os.makedirs(cache_dir, exist_ok=True)
    dest = _cache_path(cache_dir, painting)

    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest

    encoded = urllib.parse.quote(painting["file"])
    url = f"{config.COMMONS_BASE}{encoded}?width={_width(painting)}"
    headers = {"User-Agent": config.HTTP_USER_AGENT}

    tmp = dest + ".part"
    logger.info("Downloading %r from %s", painting["title"], url)
    with requests.get(url, headers=headers, stream=True, timeout=config.HTTP_TIMEOUT) as resp:
        resp.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in resp.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)

    os.replace(tmp, dest)
    logger.info("Cached %r -> %s (%d bytes)", painting["title"], dest, os.path.getsize(dest))
    return dest


def prefetch_all(cache_dir, paintings, wait, stopping):
    """Warm the cache for every painting, so the rotation keeps working
    offline. Failures are logged and skipped; the rotation tries again when it
    reaches that painting. Downloads are spaced out because Wikimedia limits
    how fast a client may fetch."""
    failed = 0
    for painting in paintings:
        if stopping():
            return
        if os.path.exists(_cache_path(cache_dir, painting)):
            continue
        try:
            ensure_local(cache_dir, painting)
        except Exception as error:
            failed += 1
            logger.warning("Could not prefetch %r: %s", painting["title"], error)
        wait(config.PREFETCH_PAUSE_SECONDS)
    if not failed:
        _remove_unused(cache_dir, paintings)


def _remove_unused(cache_dir, paintings):
    """Delete cached downloads that no configured painting uses any more."""
    keep = {os.path.basename(_cache_path(cache_dir, p)) for p in paintings}
    for name in os.listdir(cache_dir):
        if re.fullmatch(r"[0-9a-f]{16}(-\d+)?\.jpg", name) and name not in keep:
            os.remove(os.path.join(cache_dir, name))
