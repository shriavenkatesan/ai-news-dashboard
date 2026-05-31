# ── Category & Sentiment Mappings ─────────────────────────────────────────────

CATEGORIES = ["All", "World", "Malaysia", "Australia", "AI", "Tech", "Business", "Other"]

CATEGORY_ORDER = ["World", "Malaysia", "Australia", "AI", "Tech", "Business", "Other"]

CATEGORY_META = {
    "Tech":       {"icon": "💻", "css": "cat-tech"},
    "AI":         {"icon": "🤖", "css": "cat-ai"},
    "Business":   {"icon": "📈", "css": "cat-business"},
    "Politics":   {"icon": "🏛️", "css": "cat-politics"},
    "World":      {"icon": "🌍", "css": "cat-world", "label": "Global"},
    "Malaysia":   {"icon": "🇲🇾", "css": "cat-malaysia"},
    "Australia":  {"icon": "🇦🇺", "css": "cat-australia"},
    "Science":    {"icon": "🔬", "css": "cat-science"},
    "Other":      {"icon": "📌", "css": "cat-other"},
}

IMPORTANCE_META = {
    5: {"label": "🔴 Breaking",  "badge": "badge-importance-5"},
    4: {"label": "🟠 Major",     "badge": "badge-importance-4"},
    3: {"label": "🔵 Notable",   "badge": "badge-importance-3"},
    2: {"label": "🟢 Minor",     "badge": "badge-importance-2"},
    1: {"label": "⚪ Low",       "badge": "badge-importance-2"},
}

SENTIMENT_META = {
    "Positive": {"icon": "↑", "badge": "badge-positive"},
    "Negative": {"icon": "↓", "badge": "badge-negative"},
    "Mixed":    {"icon": "~", "badge": "badge-mixed"},
    "Neutral":  {"icon": "→", "badge": "badge-neutral"},
}

# ── CSS ───────────────────────────────────────────────────────────────────────

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 4rem; }

.masthead {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
    border-bottom: 3px double #1a1a1a;
    margin-bottom: 2rem;
}
.masthead-title {
    font-family: 'Playfair Display', serif;
    font-size: 4rem;
    font-weight: 700;
    letter-spacing: -1px;
    color: #1a1a1a;
    line-height: 1;
    margin: 0;
}
.masthead-subtitle {
    font-size: 0.78rem;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: #888;
    margin-top: 0.5rem;
}
.masthead-date {
    font-size: 0.82rem;
    color: #999;
    margin-top: 0.3rem;
}

.article-card {
    background: #ffffff;
    border: 1px solid #e8e8e8;
    border-left: 4px solid #1a1a1a;
    border-radius: 2px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
    transition: box-shadow 0.2s ease;
}
.article-card:hover {
    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
}

.cat-tech      { border-left-color: #2563eb; }
.cat-ai        { border-left-color: #7c3aed; }
.cat-business  { border-left-color: #059669; }
.cat-politics  { border-left-color: #dc2626; }
.cat-world     { border-left-color: #d97706; }
.cat-malaysia  { border-left-color: #0891b2; }
.cat-australia { border-left-color: #16a34a; }
.cat-science   { border-left-color: #db2777; }
.cat-other     { border-left-color: #6b7280; }

.card-meta-top {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.6rem;
    flex-wrap: wrap;
}
.badge {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.18rem 0.55rem;
    border-radius: 3px;
    background: #f0f0f0;
    color: #444;
}
.badge-importance-5 { background: #fee2e2; color: #991b1b; }
.badge-importance-4 { background: #fef3c7; color: #92400e; }
.badge-importance-3 { background: #e0f2fe; color: #075985; }
.badge-importance-2 { background: #f0fdf4; color: #166534; }
.badge-positive { background: #dcfce7; color: #166534; }
.badge-negative { background: #fee2e2; color: #991b1b; }
.badge-mixed    { background: #fef9c3; color: #854d0e; }
.badge-neutral  { background: #f1f5f9; color: #475569; }
.card-source {
    font-size: 0.72rem;
    color: #999;
    margin-left: auto;
}

.card-headline {
    font-family: 'Playfair Display', serif;
    font-size: 1.2rem;
    font-weight: 600;
    color: #1a1a1a;
    line-height: 1.35;
    margin-bottom: 0.8rem;
}

.summary-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #999;
    margin-bottom: 0.4rem;
}
.card-summary {
    font-size: 0.9rem;
    color: #374151;
    line-height: 1.7;
    margin-bottom: 1rem;
}

.insights-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #999;
    margin-bottom: 0.5rem;
}
.insight-item {
    display: flex;
    gap: 0.6rem;
    align-items: flex-start;
    font-size: 0.85rem;
    color: #1f2937;
    line-height: 1.5;
    margin-bottom: 0.4rem;
    padding: 0.4rem 0.6rem;
    background: #fafafa;
    border-radius: 4px;
}
.insight-bullet {
    color: #1a1a1a;
    font-weight: 700;
    flex-shrink: 0;
    margin-top: 1px;
}

.card-footer {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-top: 0.8rem;
    padding-top: 0.8rem;
    border-top: 1px solid #f0f0f0;
    flex-wrap: wrap;
}
.tag-pill {
    font-size: 0.68rem;
    padding: 0.18rem 0.5rem;
    background: #f8f8f8;
    border: 1px solid #e5e5e5;
    border-radius: 12px;
    color: #666;
}
.region-label { font-size: 0.72rem; color: #aaa; }
.read-link {
    margin-left: auto;
    font-size: 0.78rem;
    font-weight: 600;
    color: #1a1a1a;
    text-decoration: none;
    letter-spacing: 0.03em;
}

.section-divider {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin: 2rem 0 1.2rem;
}
.section-divider-line { flex: 1; height: 1px; background: #e0e0e0; }
.section-divider-label {
    font-family: 'Playfair Display', serif;
    font-size: 1rem;
    font-weight: 600;
    color: #1a1a1a;
    white-space: nowrap;
}

.empty-state {
    text-align: center;
    padding: 4rem 2rem;
    color: #aaa;
}
.empty-state-icon  { font-size: 3rem; margin-bottom: 1rem; }
.empty-state-text  { font-size: 1rem; }

section[data-testid="stSidebar"] { background: #1a1a1a; }
section[data-testid="stSidebar"] * { color: #e5e5e5 !important; }
section[data-testid="stSidebar"] .stTextArea textarea,
section[data-testid="stSidebar"] .stSelectbox select,
section[data-testid="stSidebar"] input {
    background: #2a2a2a !important;
    border-color: #3a3a3a !important;
    color: #e5e5e5 !important;
}
.sidebar-logo {
    font-family: 'Playfair Display', serif;
    font-size: 1.5rem;
    font-weight: 700;
    color: #ffffff !important;
    margin-bottom: 0.2rem;
}
.sidebar-tagline {
    font-size: 0.72rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #888 !important;
    margin-bottom: 1.5rem;
}
.sidebar-section {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #666 !important;
    margin: 1.2rem 0 0.5rem;
    border-top: 1px solid #2a2a2a;
    padding-top: 1rem;
}
</style>
"""


# ── HTML Builders ─────────────────────────────────────────────────────────────

def _masthead_subtitle() -> str:
    sections = [c for c in CATEGORY_ORDER if c != "Other"]
    labels = [CATEGORY_META.get(cat, {}).get("label", cat) for cat in sections]
    return " · ".join(labels)


def masthead_html(date_str: str) -> str:
    return f"""
    <div class="masthead">
        <div class="masthead-title">The Brief</div>
        <div class="masthead-subtitle">{_masthead_subtitle()}</div>
        <div class="masthead-date">{date_str}</div>
    </div>
    """


def article_card_html(article: dict) -> str:
    # Sanitize content to prevent HTML breaking
    def clean(text):
        if not text:
            return ""
        # Collapse newlines so st.markdown does not terminate the HTML block early
        text = " ".join(str(text).split())
        return (text
            .replace("&", "&amp;")
            .replace('"', "&quot;")
            .replace("'", "&#39;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

    category   = article.get("category", "Other")
    importance = article.get("importance", 1)
    sentiment  = article.get("sentiment", "Neutral")
    region     = clean(article.get("region", "Global"))
    source     = clean(article.get("source", ""))
    headline   = clean(article.get("headline", article.get("original_title", "")))
    summary    = clean(article.get("summary", ""))
    insights   = [clean(i) for i in article.get("key_insights", [])]
    tags       = [clean(t) for t in article.get("tags", [])]
    link       = article.get("link", "#")  # don't escape the URL

    cat_css   = CATEGORY_META.get(category, {}).get("css", "cat-other")
    cat_icon  = CATEGORY_META.get(category, {}).get("icon", "📌")
    imp_meta  = IMPORTANCE_META.get(importance, IMPORTANCE_META[1])
    sent_meta = SENTIMENT_META.get(sentiment, SENTIMENT_META["Neutral"])

    insights_html = ""
    if insights:
        items = "".join([
            f'<div class="insight-item"><span class="insight-bullet">→</span>{ins}</div>'
            for ins in insights
        ])
        insights_html = f'<div class="insights-label">Key Takeaways</div>{items}'

    summary_html = ""
    if summary.strip():
        summary_html = (
            f'<div class="summary-label">What Happened</div>'
            f'<div class="card-summary">{summary}</div>'
        )
    else:
        summary_html = (
            '<div class="card-summary" style="color:#888;font-style:italic">'
            'Summary not available — use Refresh Now to regenerate, or open the article below.'
            '</div>'
        )

    tags_html = "".join([f'<span class="tag-pill">{t}</span>' for t in tags])

    return (
        f'<div class="article-card {cat_css}">'
        f'<div class="card-meta-top">'
        f'<span class="badge">{cat_icon} {category}</span>'
        f'<span class="badge {imp_meta["badge"]}">{imp_meta["label"]}</span>'
        f'<span class="badge {sent_meta["badge"]}">{sent_meta["icon"]} {sentiment}</span>'
        f'<span class="card-source">{source}</span>'
        f'</div>'
        f'<div class="card-headline">{headline}</div>'
        f'{summary_html}'
        f'{insights_html}'
        f'<div class="card-footer">'
        f'{tags_html}'
        f'<span class="region-label">🌐 {region}</span>'
        f'<a class="read-link" href="{link}" target="_blank" rel="noopener noreferrer">Read full article →</a>'
        f'</div>'
        f'</div>'
    )


def section_divider_html(label: str, icon: str) -> str:
    display = CATEGORY_META.get(label, {}).get("label", label)
    return f"""
    <div class="section-divider">
        <div class="section-divider-line"></div>
        <div class="section-divider-label">{icon} {display}</div>
        <div class="section-divider-line"></div>
    </div>
    """


def empty_state_html(icon: str = "🔍", message: str = "No articles match your filters.") -> str:
    return f"""
    <div class="empty-state">
        <div class="empty-state-icon">{icon}</div>
        <div class="empty-state-text">{message}</div>
    </div>
    """