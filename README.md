# The Brief

A personal daily news dashboard that curates RSS headlines into readable briefs — so you can stay informed without opening every article.

Built with **Streamlit** and **Groq** (Llama 3.1).

## What it does

1. **Fetches** articles from trusted RSS feeds (BBC, Al Jazeera, TechCrunch, Bloomberg, and regional sources for Malaysia and Australia).
2. **Enriches** each story with Groq: a rewritten headline, a 3–4 sentence summary, and key takeaways.
3. **Caches** the result locally for the day — one auto-refresh per day, up to 3 manual refreshes.
4. **Displays** stories by section using pill navigation.

Each card shows **What Happened** and **Key Takeaways**, plus importance and sentiment tags.

## Sections

| Section   | Sources (examples)                          |
|-----------|---------------------------------------------|
| Global    | BBC News, Al Jazeera                        |
| Malaysia  | Malay Mail, Free Malaysia Today             |
| Australia | ABC News, The Guardian Australia            |
| AI        | TechCrunch AI, The Verge AI                 |
| Tech      | TechCrunch, Ars Technica                    |
| Business  | Bloomberg Markets                           |

Up to **3 top stories per section** (18 articles total per refresh).

## Requirements

- Python 3.11+
- A [Groq API key](https://console.groq.com/)

## Setup

```bash
# Clone and enter the project
cd ai-news-dashboard

# Create a virtual environment
python -m venv .venv

# Activate (Windows)
.\.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Add your API key
cp .env.example .env   # macOS / Linux
copy .env.example .env # Windows

# Then edit .env and set your key:
# GROQ_API_KEY=your_key_here
```

## Run

```bash
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`).

The first load of the day fetches feeds and writes briefs with Groq (~30–60 seconds). Later visits load from cache instantly.

To rebuild the cache from the command line:

```bash
python build_cache.py
```

## Project structure

```
app.py          Streamlit UI and refresh pipeline
fetcher.py      RSS feed fetching and filtering
processor.py    Groq summarization and categorization
cache.py        Daily cache and refresh rate limiting
network.py      TLS setup for Windows / corporate networks
styles.py       CSS and article card HTML
build_cache.py  CLI script to pre-build today's cache
```

## Configuration

| Variable       | Required | Description              |
|----------------|----------|--------------------------|
| `GROQ_API_KEY` | Yes      | Groq API key in `.env`   |

Sidebar filters let you adjust minimum importance and how many stories to show per section.

## Notes

- Digest-style newsletter entries (e.g. TLDR multi-headline posts) are filtered out — only individual articles are included.
- Cache and refresh logs (`news_cache.json`, `refresh_log.json`) are generated locally and gitignored.
- On Windows, the app uses system certificate stores so RSS and Groq HTTPS calls work reliably.
