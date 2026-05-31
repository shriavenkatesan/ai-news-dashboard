import hashlib
import re
from datetime import datetime
from html import unescape

import feedparser
import requests

from network import configure_tls

configure_tls()

USER_AGENT = "TheBrief/1.0 (+https://github.com/local/the-brief)"
REQUEST_TIMEOUT = 20

# (section, url, max articles) — real article feeds only (no TLDR digests)
FEEDS = [
    ("World", "https://feeds.bbci.co.uk/news/rss.xml", 8),
    ("World", "https://feeds.bbci.co.uk/news/world/rss.xml", 8),
    ("World", "https://www.aljazeera.com/xml/rss/all.xml", 8),
    ("Malaysia", "https://www.malaymail.com/feed/rss/malaysia", 6),
    ("Malaysia", "https://www.freemalaysiatoday.com/feed/", 6),
    ("Australia", "https://www.abc.net.au/news/feed/51120/rss.xml", 6),
    ("Australia", "https://www.theguardian.com/au/rss", 6),
    ("Business", "https://feeds.bloomberg.com/markets/news.rss", 6),
    ("Tech", "https://techcrunch.com/feed/", 5),
    ("Tech", "https://feeds.arstechnica.com/arstechnica/technology-lab", 4),
    ("AI", "https://techcrunch.com/category/artificial-intelligence/feed/", 5),
    ("AI", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", 4),
]


_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000026FF\U00002700-\U000027BF]+"
)


def _strip_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return unescape(" ".join(text.split()))


def _is_bbc_or_aljazeera(source: str, link: str) -> bool:
    blob = f"{source} {link}".lower()
    return "bbc" in blob or "aljazeera" in blob or "al jazeera" in blob


def _is_digest_not_article(title: str, link: str, summary: str, source: str = "") -> bool:
    """TLDR and similar feeds publish one digest per day, not real articles."""
    link_l = (link or "").lower()
    source_l = (source or "").lower()
    if "tldr.tech" in link_l or "tldr" in source_l:
        return True
    # Multi-headline digest: "Story A 🚀, Story B 💼, Story C 🤖"
    if title.count(",") >= 2:
        return True
    if len(_EMOJI_RE.findall(title)) >= 2 and "," in title:
        return True
    if not summary.strip() and len(title) < 120 and "," in title:
        return True
    return False


def _fetch_feed(url: str) -> feedparser.FeedParserDict:
    response = requests.get(
        url,
        timeout=REQUEST_TIMEOUT,
        headers={"User-Agent": USER_AGENT},
    )
    response.raise_for_status()
    return feedparser.parse(response.content)


def fetch_articles(max_per_feed=None):
    articles = []
    seen = set()
    errors = []

    for feed_category, url, limit in FEEDS:
        per_feed = limit if max_per_feed is None else min(limit, max_per_feed)
        try:
            feed = _fetch_feed(url)
        except Exception as exc:
            errors.append(f"{feed_category}: {url} — {exc}")
            print(f"  Feed error ({feed_category}): {exc}")
            continue

        for entry in feed.entries[:per_feed]:
            title = entry.get("title", "").strip()
            if not title:
                continue

            raw_summary = entry.get("summary", entry.get("description", ""))
            summary = _strip_html(raw_summary)[:1000]
            link = entry.get("link", "")

            source_name = feed.feed.get("title", url)

            if _is_digest_not_article(title, link, summary, source_name):
                continue

            h = hashlib.md5((link or title).lower().encode()).hexdigest()
            if h in seen:
                continue
            seen.add(h)

            articles.append({
                "id": h,
                "title": title,
                "summary": summary,
                "link": link,
                "source": source_name,
                "published": entry.get("published", str(datetime.now())),
                "feed_category": feed_category,
                "from_bbc_aj": _is_bbc_or_aljazeera(source_name, link),
            })

    if errors:
        print(f"  {len(errors)} feed(s) failed to load")
    print(f"  Fetched {len(articles)} articles from RSS")
    return articles
