import streamlit as st
from datetime import datetime

from network import configure_tls

configure_tls()

from fetcher import fetch_articles
from processor import process_articles
from cache import save, load, can_refresh, record_refresh, refreshes_remaining
from styles import (
    CSS, CATEGORIES, CATEGORY_META,
    masthead_html, article_card_html,
    section_divider_html, empty_state_html,
)

PILL_ORDER = ["World", "Malaysia", "Australia", "AI", "Tech", "Business"]

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="The Brief",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)
st.markdown(CSS, unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">The Brief</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-tagline">Your daily intelligence feed</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">Topics</div>', unsafe_allow_html=True)
    topics = st.text_area(
        "Interests",
        value="global breaking news, Malaysia, Australia, business, technology, AI",
        height=110,
        label_visibility="collapsed"
    )

    st.markdown('<div class="sidebar-section">Filters</div>', unsafe_allow_html=True)
    min_importance = st.slider("Min importance", 1, 5, 1)
    max_per_cat    = st.slider("Top stories per category", 1, 10, 3)

    st.markdown('<div class="sidebar-section">Feed</div>', unsafe_allow_html=True)

    # Show remaining refreshes
    remaining = refreshes_remaining()
    allowed, used, _ = can_refresh()

    if allowed:
        refresh_btn = st.button(
            f"⟳  Refresh Now  ({remaining} left today)",
            use_container_width=True
        )
    else:
        st.button(
            "⟳  Refresh Now  (limit reached)",
            use_container_width=True,
            disabled=True
        )
        refresh_btn = False
        st.caption("Daily refresh limit reached. Resets at midnight.")

    st.caption("Auto-refreshes once daily · Max 3 manual refreshes")

def _run_pipeline():
    status = st.status("Building today's brief…", expanded=True)
    status.write("Step 1/2 — Fetching articles from RSS feeds")
    raw_articles = fetch_articles()
    if not raw_articles:
        status.update(label="Fetch failed", state="error")
        return [], ["Could not fetch any RSS feeds. Check your internet connection."]

    status.write(f"Step 2/2 — Groq is writing briefs for {len(raw_articles)} articles (about 2 minutes)")
    result = process_articles(raw_articles, topics)

    curated = result.get("articles", [])
    errors = result.get("errors", [])
    if curated:
        save(curated)
        status.update(label=f"Ready — {len(curated)} briefs written", state="complete")
    else:
        status.update(label="Brief build failed", state="error")
    return curated, errors


# ── Load / Refresh Pipeline ───────────────────────────────────────────────────
articles = load()  # also purges stale cache when invalid
pipeline_errors = []

# First load of the day (no cache) — always allowed, doesn't count toward limit
if articles is None and not st.session_state.get("brief_build_done"):
    articles, pipeline_errors = _run_pipeline()
    st.session_state.brief_build_done = True
    if articles:
        record_refresh()
        st.toast(f"✅ Curated {len(articles)} briefs", icon="📰")
        st.rerun()
    else:
        st.error("Could not build your brief. See messages below.")
        st.info(
            "If you see a Groq token limit message, wait ~10 minutes and click "
            "**Refresh Now** in the sidebar. The old digest cache has been cleared."
        )

# Manual refresh — only if within limit
elif refresh_btn:
    allowed, used, remaining = can_refresh()
    if allowed:
        st.session_state.brief_build_done = False
        articles, pipeline_errors = _run_pipeline()
        if articles:
            record_refresh()
            st.toast(f"✅ Refreshed — {len(articles)} briefs ready", icon="📰")
            st.rerun()
        else:
            st.error("Refresh failed — no enriched briefs were generated.")
    else:
        st.warning("Daily refresh limit reached. Come back tomorrow!")

for msg in pipeline_errors:
    st.warning(msg)

if not articles:
    st.markdown(empty_state_html("📭", "No articles loaded yet. Hit <strong>Refresh Now</strong> in the sidebar."), unsafe_allow_html=True)
    st.stop()

# ── Filter ────────────────────────────────────────────────────────────────────
filtered = [a for a in articles if a.get("importance", 0) >= min_importance]

grouped = {}
for a in filtered:
    cat = a.get("category", "Other")
    grouped.setdefault(cat, []).append(a)

for cat in grouped:
    grouped[cat].sort(key=lambda x: -x.get("importance", 0))

available_cats = [c for c in PILL_ORDER if c in grouped]

# ── Masthead ──────────────────────────────────────────────────────────────────
today = datetime.now().strftime("%A, %B %d, %Y").replace(" 0", " ")
st.markdown(masthead_html(today), unsafe_allow_html=True)

if not available_cats:
    st.markdown(empty_state_html("🔍", "No articles found. Try lowering the importance filter or hit Refresh Now."), unsafe_allow_html=True)
    st.stop()


def _pill_label(cat: str) -> str:
    icon = CATEGORY_META.get(cat, {}).get("icon", "📌")
    display = CATEGORY_META.get(cat, {}).get("label", cat)
    return f"{icon} {display} ({len(grouped.get(cat, []))})"


# ── Section pills (fixed order via st.pills) ───────────────────────────────────
default_cat = (
    st.session_state.selected_cat
    if st.session_state.get("selected_cat") in PILL_ORDER
    else available_cats[0]
)

selected = st.pills(
    "Section",
    options=PILL_ORDER,
    default=default_cat,
    format_func=_pill_label,
    label_visibility="collapsed",
    key="section_pills",
)

if selected:
    st.session_state.selected_cat = selected
elif default_cat:
    selected = default_cat
    st.session_state.selected_cat = selected
else:
    selected = PILL_ORDER[0]

st.markdown("<div style='margin-top:0.5rem'></div>", unsafe_allow_html=True)

# ── Selected section ──────────────────────────────────────────────────────────
cat_articles = grouped.get(selected, [])[:max_per_cat]
icon = CATEGORY_META.get(selected, {}).get("icon", "📌")

st.markdown(section_divider_html(selected, icon), unsafe_allow_html=True)

if not cat_articles:
    st.markdown(empty_state_html("🔍", f"No stories in this section. Try another pill or lower the importance filter."), unsafe_allow_html=True)
else:
    for article in cat_articles:
        st.html(article_card_html(article))