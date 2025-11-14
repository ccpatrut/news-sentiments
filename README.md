# News Scraper

A modular Python tool to fetch financial, political, and macroeconomic news from multiple sources including News API and direct website scrapers.

## 🌟 Features

### News Sources

**API-Based (News API):**
- 📊 **Financial News** - Business, stocks, markets, trading
- 🏛️ **Political News** - Politics, elections, policy, government
- 💹 **Macroeconomic News** - Economy, inflation, interest rates, Fed, GDP, unemployment
- 💻 **Technology News** - Tech sector, AI, startups
- ₿ **Cryptocurrency News** - Bitcoin, Ethereum, blockchain
- ⚡ **Energy News** - Oil, gas, renewables

**Direct Scrapers (No API Key Needed!):**
- 💰 **Investing.com** - Financial markets and analysis
- 📈 **MarketWatch** - Market news and analysis
- 📊 **Yahoo Finance** - Business and financial news
- 🌐 **Reuters Finance** - Global financial news

**Reddit Integration (Optional):**
- 🤖 **r/algotrading** - Algorithmic trading discussions
- 🚀 **r/wallstreetbets** - Retail sentiment & trending tickers
- 📈 **r/stocks** - Stock market discussions
- 💼 **r/investing** - Long-term investment strategies
- 📊 **r/options** - Options trading & strategies
- 🔍 **r/SecurityAnalysis** - Fundamental analysis

### Capabilities

- ✅ Modular architecture following SOLID principles
- ✅ Multiple news sources (API + direct scraping + Reddit)
- ✅ Reddit sentiment analysis & trending tickers
- ✅ Optional full article content scraping
- ✅ CSV export with timestamps
- ✅ Deduplication and data cleaning
- ✅ Easy to extend with new sources

## 🏗️ Architecture

The project follows SOLID principles with a clean, modular architecture:

```
news_scraper/
├── __init__.py          # Package initialization
├── main.py              # Clean entry point
├── app.py               # Application orchestrator
├── config.py            # Configuration management
├── news_api_client.py   # News API client
├── news_fetchers.py     # Category-specific fetchers (Strategy Pattern)
├── direct_scrapers.py   # Direct website scrapers
├── web_scraper.py       # Article content scraper
├── data_processor.py    # Data transformation and storage
└── display.py           # Console output formatting
```

### Design Patterns Used

- **Strategy Pattern**: Different news fetchers for different categories
- **Dependency Injection**: Components receive dependencies via constructor
- **Composition over Inheritance**: App composes multiple services
- **Single Responsibility**: Each module has one clear purpose
- **Open/Closed Principle**: Easy to add new scrapers without modifying existing code

## 🚀 Setup

### 1. Install Dependencies

This project uses `uv` for dependency management:

```bash
uv sync
```

### 2. Configure Environment

Create a `.env` file:

```bash
cp env.example .env
```

Edit `.env` and configure:

```env
# Required for News API sources
NEWS_API_KEY=your_api_key_here

# Optional: Scrape full article content (slower but complete)
SCRAPE_FULL_CONTENT=false

# Optional: Enable direct scrapers (Investing.com, MarketWatch, etc.)
USE_DIRECT_SCRAPERS=false

# Optional: Enable Reddit integration
USE_REDDIT=true
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret

# Advanced options
REQUEST_TIMEOUT=15
SCRAPE_DELAY=1.0
```

### 3. Get Your News API Key

1. Go to [https://newsapi.org/register](https://newsapi.org/register)
2. Sign up (no credit card required)
3. Copy your API key to `.env`

**Free tier includes:**
- ✅ 1,000 requests per day
- ✅ 30,000+ news sources
- ✅ Real-time news

### 4. (Optional) Get Reddit API Credentials

For Reddit integration, see [REDDIT_SETUP.md](REDDIT_SETUP.md) for detailed instructions.

**Quick setup:**
1. Go to [https://www.reddit.com/prefs/apps](https://www.reddit.com/prefs/apps)
2. Create a "script" app
3. Copy CLIENT_ID and CLIENT_SECRET to `.env`

## 📖 Usage

### Basic Usage

```bash
uv run news_scraper
```

This will:
1. Fetch news from News API (business, political, macro)
2. Optionally fetch from direct scrapers (if enabled)
3. Remove duplicates and clean data
4. Display top 15 headlines
5. Save all articles to `news_YYYYMMDD_HHMMSS.csv`

### Advanced Usage

You can customize the application by modifying `news_scraper/app.py`:

```python
from news_scraper.config import AppConfig
from news_scraper.app import NewsScraperApp
from news_scraper.news_fetchers import TechnologyNews, CryptocurrencyNews

# Load config
config = AppConfig.from_env()

# Create app
app = NewsScraperApp(config)

# Add additional categories
app.add_category(TechnologyNews(app.api_client, app.scraper))
app.add_category(CryptocurrencyNews(app.api_client, app.scraper))

# Enable direct scrapers
app.enable_direct_scrapers(True)

# Run
app.run()
```

## 🔧 Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NEWS_API_KEY` | *required* | Your News API key |
| `SCRAPE_FULL_CONTENT` | `false` | Scrape full article content from URLs |
| `USE_DIRECT_SCRAPERS` | `false` | Enable Investing.com, MarketWatch, etc. |
| `REQUEST_TIMEOUT` | `15` | Request timeout in seconds |
| `SCRAPE_DELAY` | `1.0` | Delay between scrape requests (seconds) |

### Full Article Content

News API only provides ~200 characters of content on the free tier. To get full articles:

**Option 1: Enable scraping (recommended)**
```env
SCRAPE_FULL_CONTENT=true
```
- Scrapes full text from article URLs
- Takes longer (~0.5s per article)
- Complete article text in CSV

**Option 2: Use direct scrapers**
```env
USE_DIRECT_SCRAPERS=true
```
- Fetches directly from financial news sites
- No API limits
- Additional sources beyond News API

## 📊 Output

The generated CSV file contains:

| Column | Description |
|--------|-------------|
| `title` | Article headline |
| `description` | Brief description |
| `content` | Article content (truncated or full depending on config) |
| `source` | News source name |
| `author` | Article author (if available) |
| `published_at` | Publication timestamp (ISO format) |
| `url` | Link to full article |

## 🎯 Extending the Application

### Adding a New News Category

```python
from news_scraper.news_fetchers import NewsCategory

class CustomNews(NewsCategory):
    """Fetcher for custom news category."""
    
    def fetch(self, page_size: int = 50):
        print(f"\n{self.get_emoji()} Fetching {self.get_name()}...")
        articles = self.api_client.fetch_top_headlines(
            query='your custom query',
            page_size=page_size
        )
        print(f"✓ Found {len(articles)} articles")
        return articles
    
    def get_name(self):
        return "Custom News"
    
    def get_emoji(self):
        return "🎯"
```

### Adding a New Direct Scraper

```python
from news_scraper.direct_scrapers import DirectNewsScraper

class CustomSiteScraper(DirectNewsScraper):
    """Scraper for custom news website."""
    
    def fetch_news(self, limit: int = 50):
        # Implement scraping logic
        pass
    
    def get_source_name(self):
        return "Custom Site"
```

## 🛡️ Error Handling

The application includes comprehensive error handling:

- ✅ Missing API key detection
- ✅ Network timeout handling
- ✅ Graceful scraper failures
- ✅ Data validation
- ✅ Keyboard interrupt support

## 📝 API Limits

**News API (Free Tier):**
- ✅ 1,000 requests/day
- ✅ 30,000+ sources
- ⚠️ Content truncated to ~200 chars
- ⚠️ 1 month article delay on "everything" endpoint

**Direct Scrapers:**
- ✅ No API key required
- ✅ Full article content
- ⚠️ Subject to rate limiting (built-in delays)
- ⚠️ May break if site structure changes

## 🤝 Contributing

To add new features:

1. Create new modules following SOLID principles
2. Use dependency injection
3. Add proper type hints
4. Document with docstrings
5. Update this README

## 📄 License

MIT

## 🙏 Acknowledgments

- News API for comprehensive news coverage
- BeautifulSoup for HTML parsing
- Financial news sites for their content
