import hashlib
import logging
import os
import urllib.parse

import requests

from . import config

logger = logging.getLogger(__name__)


def _cache_path(cache_dir, painting):
    digest = hashlib.sha1(painting["file"].encode("utf-8")).hexdigest()[:16]
    return os.path.join(cache_dir, f"{digest}.jpg")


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
    url = f"{config.COMMONS_BASE}{encoded}?width={config.FETCH_WIDTH}"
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


def prefetch_all(cache_dir, paintings):
    """Warm the cache for every painting. Failures are logged and skipped
    so one bad/renamed file doesn't block the whole rotation."""
    ok, failed = [], []
    for p in paintings:
        try:
            ensure_local(cache_dir, p)
            ok.append(p)
        except Exception:
            logger.exception("Failed to fetch %r, will skip in rotation", p["title"])
            failed.append(p)
    return ok, failed
