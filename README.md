# News Scraper

A Python tool to fetch the latest financial, political, and macroeconomic news using the News API.

## Features

- 📊 **Financial News** - Business, stocks, markets, trading
- 🏛️ **Political News** - Politics, elections, policy, government
- 💹 **Macroeconomic News** - Economy, inflation, interest rates, Fed, GDP, unemployment
- 💾 **CSV Export** - Saves all articles to timestamped CSV files
- 🆓 **Free API** - 1,000 requests/day with News API

## Setup

### 1. Get Your Free API Key

1. Go to [https://newsapi.org/register](https://newsapi.org/register)
2. Sign up (no credit card required)
3. Copy your API key

### 2. Install Dependencies

This project uses `uv` for dependency management:

```bash
uv sync
```

### 3. Set Your API Key

Create a `.env` file in the project root:

```bash
cp env.example .env
```

Then edit `.env` and add your API key:

```
NEWS_API_KEY=your_actual_api_key_here
```

**Alternative:** You can also use environment variables:

```bash
export NEWS_API_KEY='your_api_key_here'
```

## Usage

Run the news scraper:

```bash
uv run news_scraper
```

This will:
1. Fetch the latest business news (100 articles)
2. Fetch political news (50 articles)
3. Fetch macroeconomic news (50 articles)
4. Remove duplicates
5. Display the top 15 headlines
6. Save all articles to a CSV file (`news_YYYYMMDD_HHMMSS.csv`)

## Output

The generated CSV file contains:
- `title` - Article headline
- `description` - Brief description
- `content` - Article content (may be truncated)
- `source` - News source name
- `author` - Article author
- `published_at` - Publication timestamp
- `url` - Link to full article

## API Limits

News API free tier:
- ✅ 1,000 requests per day
- ✅ 30,000+ news sources
- ✅ Real-time news
- ⚠️ Developer mode restrictions apply

## Example Output

```
🗞️  News Scraper - Financial, Political & Macro News
============================================================
Using News API (newsapi.org) - 1,000 requests/day free!

📊 Fetching Financial/Business News...
   API Status: 70 total results available
✓ Found 70 business articles

🏛️  Fetching Political News...
   API Status: 45 total results available
✓ Found 45 political articles

💹 Fetching Macroeconomic News...
   API Status: 38 total results available
✓ Found 38 macroeconomic articles

📰 Total unique articles: 142
```

## License

MIT

