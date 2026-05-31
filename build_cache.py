"""One-off script to build today's enriched news cache."""
import sys

from network import configure_tls

configure_tls()

from cache import load, purge_if_invalid, save
from fetcher import fetch_articles
from processor import process_articles


def main() -> int:
    purge_if_invalid()
    print("Fetching RSS feeds...", flush=True)
    raw = fetch_articles()
    print(f"Fetched {len(raw)} articles", flush=True)
    if not raw:
        print("ERROR: No articles fetched", flush=True)
        return 1

    print("Running Groq enrichment (about 2 minutes)...", flush=True)
    result = process_articles(raw)
    articles = result.get("articles", [])
    errors = result.get("errors", [])

    for err in errors:
        print(f"WARNING: {err}", flush=True)

    if not articles:
        print("ERROR: No enriched articles produced", flush=True)
        return 1

    save(articles)
    loaded = load()
    sample = articles[0]
    print(f"Saved {len(articles)} briefs", flush=True)
    print(f"Cache valid: {loaded is not None}", flush=True)
    print(f"Sample headline: {sample['headline'][:90]}", flush=True)
    print(f"Sample summary length: {len(sample['summary'])} chars", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
