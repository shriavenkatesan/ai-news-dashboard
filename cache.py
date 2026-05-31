# cache.py — save/load articles + daily refresh rate limiter
import json
import os
import re
from datetime import date

CACHE_FILE      = "news_cache.json"
RATE_LIMIT_FILE = "refresh_log.json"
MAX_REFRESHES   = 3
CACHE_VERSION   = 7
MIN_SUMMARY_LEN = 80

_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000026FF\U00002700-\U000027BF]+"
)


def _is_digest_cached(article: dict) -> bool:
    link = (article.get("link") or "").lower()
    source = (article.get("source") or "").lower()
    headline = article.get("headline") or article.get("original_title") or ""
    if "tldr.tech" in link or "tldr" in source:
        return True
    if headline.count(",") >= 2 and len(_EMOJI_RE.findall(headline)) >= 2:
        return True
    return False


def _is_fully_enriched(articles: list) -> bool:
    if not articles:
        return False
    for article in articles:
        if not article.get("enriched"):
            return False
        if _is_digest_cached(article):
            return False
        if len((article.get("summary") or "").strip()) < MIN_SUMMARY_LEN:
            return False
        if not (article.get("headline") or "").strip():
            return False
    return True


def _read_cache_file() -> dict | None:
    if not os.path.exists(CACHE_FILE):
        return None
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def purge_if_invalid() -> bool:
    """Delete stale cache on disk. Returns True if file was removed."""
    data = _read_cache_file()
    if data is None:
        return False

    valid = (
        data.get("version") == CACHE_VERSION
        and data.get("date") == str(date.today())
        and _is_fully_enriched(data.get("articles") or [])
    )
    if valid:
        return False

    try:
        os.remove(CACHE_FILE)
        print("Removed stale cache file")
    except OSError:
        pass
    return True


# ── Article Cache ─────────────────────────────────────────────────────────────

def save(articles):
    data = {
        "version":  CACHE_VERSION,
        "date":     str(date.today()),
        "articles": articles,
    }
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(articles)} articles to cache")


def load():
    purge_if_invalid()
    data = _read_cache_file()
    if data is None:
        return None

    if data.get("version") != CACHE_VERSION:
        return None
    if data.get("date") != str(date.today()):
        return None

    articles = data.get("articles") or []
    if not _is_fully_enriched(articles):
        purge_if_invalid()
        return None

    print(f"Loaded {len(articles)} articles from cache")
    return articles


# ── Rate Limiter ──────────────────────────────────────────────────────────────

def _load_rate_log() -> dict:
    if not os.path.exists(RATE_LIMIT_FILE):
        return {"date": str(date.today()), "count": 0}
    try:
        with open(RATE_LIMIT_FILE) as f:
            log = json.load(f)
        if log.get("date") != str(date.today()):
            return {"date": str(date.today()), "count": 0}
        return log
    except Exception:
        return {"date": str(date.today()), "count": 0}


def _save_rate_log(log: dict):
    with open(RATE_LIMIT_FILE, "w") as f:
        json.dump(log, f)


def can_refresh() -> tuple[bool, int, int]:
    log = _load_rate_log()
    used      = log.get("count", 0)
    remaining = max(0, MAX_REFRESHES - used)
    allowed   = used < MAX_REFRESHES
    return allowed, used, remaining


def record_refresh():
    log = _load_rate_log()
    log["count"] = log.get("count", 0) + 1
    _save_rate_log(log)
    print(f"Refresh {log['count']}/{MAX_REFRESHES} used today")


def refreshes_remaining() -> int:
    _, _, remaining = can_refresh()
    return remaining
