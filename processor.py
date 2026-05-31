# processor.py
import time

from llm import LLMQuotaExceeded, complete_json, configuration_hint, is_configured

REQUIRED_CATEGORIES = ["World", "Malaysia", "Australia", "AI", "Tech", "Business"]
CANDIDATES_PER_CATEGORY = 3
TOP_PER_CATEGORY = 3
LLM_DELAY_SEC = 0.25
MIN_SUMMARY_LEN = 80

SECTION_GUIDANCE = {
    "World": "Breaking global news from BBC and Al Jazeera.",
    "Tech": "Technology products, startups, and software.",
    "AI": "Artificial intelligence, ML, LLMs, and AI policy.",
    "Business": "Markets, economy, corporate news.",
    "Malaysia": "News about Malaysia only.",
    "Australia": "News about Australia only.",
}


def _prefilter_by_category(articles: list) -> dict[str, list]:
    buckets = {cat: [] for cat in REQUIRED_CATEGORIES}
    used_ids = set()

    for article in articles:
        feed_category = article.get("feed_category")
        if (
            feed_category in buckets
            and len(buckets[feed_category]) < CANDIDATES_PER_CATEGORY
            and article["id"] not in used_ids
        ):
            buckets[feed_category].append(article)
            used_ids.add(article["id"])

    for cat in REQUIRED_CATEGORIES:
        print(f"  {cat}: {len(buckets[cat])} candidates")
    return buckets


def _summarize_one(article: dict, category: str) -> dict | None:
    guidance = SECTION_GUIDANCE.get(category, f"{category} news")
    rss = (article.get("summary") or "").strip()
    content = rss if rss else article.get("title", "")

    prompt = f"""Write one {category} news brief. {guidance}
Rewrite the headline in plain English (no emoji). Write a 3-4 sentence summary so the reader need not open the article. Add 4 short takeaways.

JSON only:
{{"headline":"...","summary":"...","key_insights":["...","...","...","..."],"importance":3,"sentiment":"Neutral","tags":["..."],"region":"Global"}}

Title: {article['title']}
Text: {content[:700]}"""

    item = complete_json(prompt)
    if not item:
        return None

    headline = (item.get("headline") or "").strip()
    summary = (item.get("summary") or "").strip()
    if headline and len(summary) >= MIN_SUMMARY_LEN:
        return item

    print("    thin LLM response")
    return None


def _build_article(orig: dict, item: dict, category: str) -> dict | None:
    insights = item.get("key_insights", [])
    if isinstance(insights, str):
        insights = [insights]
    if not isinstance(insights, list):
        insights = []

    summary = (item.get("summary") or "").strip()
    headline = (item.get("headline") or "").strip()
    if not headline or len(summary) < MIN_SUMMARY_LEN:
        return None

    importance = int(item.get("importance", 3))
    if category == "World" and orig.get("from_bbc_aj"):
        importance = max(importance, 3)

    return {
        "id": orig["id"],
        "link": orig["link"],
        "source": orig["source"],
        "published": orig["published"],
        "original_title": orig["title"],
        "headline": headline,
        "summary": summary,
        "key_insights": [str(i) for i in insights if i][:5],
        "category": category,
        "region": item.get("region", "Global"),
        "importance": importance,
        "sentiment": item.get("sentiment", "Neutral"),
        "tags": item.get("tags", []) if isinstance(item.get("tags"), list) else [],
        "enriched": True,
    }


def _process_category_batch(candidates: list, category: str) -> list:
    if not candidates:
        return []

    result = []
    for orig in candidates:
        print(f"    summarizing: {orig['title'][:60]}...")
        item = _summarize_one(orig, category)
        time.sleep(LLM_DELAY_SEC)
        if not item:
            continue
        built = _build_article(orig, item, category)
        if built:
            result.append(built)

    print(f"  {category}: {len(result)}/{len(candidates)} enriched")
    return result


def _finalize_top_per_category(articles: list) -> list:
    by_cat = {cat: [] for cat in REQUIRED_CATEGORIES}
    for article in articles:
        cat = article.get("category")
        if cat in by_cat:
            by_cat[cat].append(article)

    final = []
    for cat in REQUIRED_CATEGORIES:
        items = sorted(by_cat[cat], key=lambda x: -x.get("importance", 0))
        final.extend(items[:TOP_PER_CATEGORY])
    return final


def _fill_shortfall(result: list, originals: list, category: str) -> list:
    cat_articles = [a for a in result if a.get("category") == category]
    shortfall = TOP_PER_CATEGORY - len(cat_articles)
    if shortfall <= 0:
        return result

    used_ids = {a["id"] for a in result}
    pool = [
        o for o in originals
        if o.get("feed_category") == category and o["id"] not in used_ids
    ]

    for orig in pool:
        if shortfall <= 0:
            break
        print(f"    backfill: {orig['title'][:60]}...")
        item = _summarize_one(orig, category)
        time.sleep(LLM_DELAY_SEC)
        if not item:
            continue
        built = _build_article(orig, item, category)
        if built:
            result.append(built)
            used_ids.add(orig["id"])
            shortfall -= 1

    return result


def process_articles(articles, topics="global news, Malaysia, Australia, business, technology, AI"):
    del topics

    if not articles:
        return {"articles": [], "enriched": 0, "errors": ["No articles fetched from RSS feeds."]}

    if not is_configured():
        return {
            "articles": [],
            "enriched": 0,
            "errors": [configuration_hint()],
        }

    print(f"\nPre-filtering {len(articles)} fetched articles...")
    buckets = _prefilter_by_category(articles)

    result = []
    quota_error = None
    try:
        for cat in REQUIRED_CATEGORIES:
            candidates = buckets.get(cat, [])
            if candidates:
                result.extend(_process_category_batch(candidates, cat))
            if quota_error:
                break
            result = _fill_shortfall(result, articles, cat)
    except LLMQuotaExceeded as exc:
        quota_error = str(exc)

    final = _finalize_top_per_category(result)
    enriched = len(final)
    errors = []
    if quota_error:
        errors.append(quota_error)
    if enriched == 0 and not quota_error:
        errors.append(
            "Could not enrich any articles. Check LLM_MODEL, your API key, and network settings."
        )
    elif enriched == 0 and quota_error:
        errors.append("No briefs were saved — refresh once your LLM quota resets.")

    print(f"\nDone: {enriched} enriched articles ready")
    return {"articles": final, "enriched": enriched, "errors": errors}
