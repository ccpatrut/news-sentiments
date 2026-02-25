# AGENTS.md

## Cursor Cloud specific instructions

### Project overview

News Scraper is a Python 3.13 CLI tool that fetches financial/political/macro news from multiple sources (News API, direct website scrapers, Reddit). It uses `uv` for dependency management. There are no tests, no linters, no CI, and no web server — it is a single-run CLI application.

### Running the application

```bash
uv run news_scraper
```

See `README.md` for full usage and configuration details.

### Key caveats

- **NEWS_API_KEY is required.** The app raises `ValueError` on startup without it. Set it in `.env` (copy from `env.example`) or as an environment variable. Get a free key at https://newsapi.org/register (1,000 req/day).
- **No tests or linters are configured.** Use `python -m py_compile <file>` for basic syntax checking. All source files are under `news_scraper/`.
- **`.env` is gitignored.** Never commit API keys. The `env.example` file serves as the template.
- **Optional features** (Reddit, direct scrapers, full content scraping) are off by default and controlled via `.env` variables. Reddit requires separate API credentials.
- **psycopg2-binary** is listed as a dependency but is unused in the codebase (likely planned for future use).
