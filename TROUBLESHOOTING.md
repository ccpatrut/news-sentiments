# Troubleshooting Guide

## Common Issues and Solutions

### 403 Forbidden Errors with Direct Scrapers

**Problem:** You're seeing multiple "403 Forbidden" errors when `USE_DIRECT_SCRAPERS=true`

**Why this happens:**
Financial news websites (Investing.com, MarketWatch, Bloomberg, etc.) have **anti-bot protection** to prevent automated scraping. They detect and block:
- Automated request patterns
- Missing browser cookies
- Suspicious user agents
- High request rates
- Headless browser signatures

**Solutions:**

#### Option 1: Use News API Only (Recommended)
```env
USE_DIRECT_SCRAPERS=false
SCRAPE_FULL_CONTENT=false
```

This is the **most reliable approach**:
- ✅ No 403 errors
- ✅ 1,000 requests/day free
- ✅ 30,000+ sources
- ✅ Legal and ToS-compliant
- ⚠️ Content truncated (~200 chars)

#### Option 2: Enable Full Content Scraping (Good Compromise)
```env
USE_DIRECT_SCRAPERS=false
SCRAPE_FULL_CONTENT=true
```

This gives you:
- ✅ Headlines from News API
- ✅ Full article content scraped from URLs
- ⚠️ Slower (adds ~0.5s per article)
- ⚠️ Some article URLs may still fail

#### Option 3: Use RSS Feeds Instead

RSS feeds are more scraper-friendly. Create a custom fetcher:

```python
import feedparser

class RSSFeedScraper:
    def fetch_from_feed(self, feed_url):
        feed = feedparser.parse(feed_url)
        articles = []
        for entry in feed.entries:
            articles.append({
                'title': entry.title,
                'description': entry.summary,
                'url': entry.link,
                'published_at': entry.published,
                'source': feed.feed.title,
            })
        return articles

# Example RSS feeds:
# - Reuters: https://www.reutersagency.com/feed/
# - MarketWatch: https://www.marketwatch.com/rss/
# - Investing.com: https://www.investing.com/rss/news.rss
```

#### Option 4: Use Selenium/Playwright for Complex Sites

For sites with heavy JavaScript or anti-bot protection:

```python
# Add to dependencies
# playwright>=1.40.0

from playwright.sync_api import sync_playwright

class PlaywrightScraper:
    def fetch_with_browser(self, url):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto(url)
            content = page.content()
            browser.close()
            return content
```

**Note:** This is slower and more resource-intensive.

### Rate Limiting Errors (429)

**Problem:** "Too many requests" errors

**Solution:**
Increase the delay between requests:
```env
SCRAPE_DELAY=2.0  # Increase to 2 seconds
```

### Timeout Errors

**Problem:** Requests timing out

**Solution:**
Increase the timeout:
```env
REQUEST_TIMEOUT=30  # Increase to 30 seconds
```

### News API Errors

#### "Invalid API Key"
- Check your `.env` file has the correct key
- Verify the key is active at https://newsapi.org/account

#### "Request limit reached"
- Free tier: 1,000 requests/day
- Wait 24 hours or upgrade to paid plan
- Each category fetch counts as 1 request

#### "Source not found"
- Some sources may be unavailable
- Try different queries or categories

### Content Scraping Fails

**Problem:** Full content scraping returns None or empty text

**Reasons:**
1. **Paywall**: Article behind subscription
2. **JavaScript-rendered**: Content loaded dynamically
3. **Anti-scraping**: Site blocks automated access
4. **Changed HTML structure**: Selectors no longer match

**Solutions:**
- Accept truncated content from News API
- Use article URLs for manual reading
- Implement site-specific scrapers
- Use Selenium/Playwright for JS-heavy sites

## Best Practices

### Recommended Configuration for Reliability

```env
NEWS_API_KEY=your_actual_key
SCRAPE_FULL_CONTENT=false
USE_DIRECT_SCRAPERS=false
REQUEST_TIMEOUT=15
SCRAPE_DELAY=1.0
```

### Recommended Configuration for Maximum Data

```env
NEWS_API_KEY=your_actual_key
SCRAPE_FULL_CONTENT=true
USE_DIRECT_SCRAPERS=false  # Skip problematic direct scrapers
REQUEST_TIMEOUT=30
SCRAPE_DELAY=1.5
```

### Rate Limiting Best Practices

1. **Don't run too frequently**: Space out scrapes (e.g., once per hour)
2. **Respect robots.txt**: Check site's scraping policy
3. **Use appropriate delays**: 1-2 seconds between requests
4. **Handle failures gracefully**: Don't retry immediately on 403

### Legal Considerations

⚠️ **Important:**
- Web scraping legality varies by jurisdiction
- Always check website Terms of Service
- News API usage is governed by their ToS
- Respect rate limits and robots.txt
- Consider using official APIs when available

## Alternative Approaches

If you're hitting too many blocks, consider:

### 1. Official APIs
Many news sources offer official APIs:
- **Bloomberg Terminal API** (paid)
- **Financial Times API** (paid)
- **Alpha Vantage** (free tier available)
- **Finnhub** (free tier available)

### 2. News Aggregators
Use aggregator APIs:
- **News API** (what we use) ✅
- **GNews API** (100 requests/day free)
- **Currents API** (free tier)
- **Event Registry** (free tier)

### 3. RSS Feeds
Most reliable for automated collection:
- No authentication needed
- Designed for programmatic access
- Rarely blocked
- Legal and ToS-compliant

### 4. Data Providers
For serious financial applications:
- **Refinitiv** (formerly Thomson Reuters)
- **FactSet**
- **S&P Capital IQ**
- **Quandl** (free for some datasets)

## Debugging

### Enable Verbose Logging

Modify `direct_scrapers.py` to see more details:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Test Individual Scrapers

```python
from news_scraper.direct_scrapers import InvestingComScraper

scraper = InvestingComScraper()
articles = scraper.fetch_news(limit=5)
print(f"Got {len(articles)} articles")
```

### Check Response Status

```python
import requests

url = "https://www.investing.com/news/stock-market-news"
response = requests.get(url, headers={
    'User-Agent': 'Mozilla/5.0 ...'
})
print(f"Status: {response.status_code}")
print(f"Headers: {response.headers}")
```

## Getting Help

If issues persist:

1. Check News API status: https://newsapi.org/status
2. Review website robots.txt: `https://site.com/robots.txt`
3. Test with smaller page sizes
4. Try different news categories
5. Fallback to News API only (most reliable)

## Summary

**The 403 errors are normal** when trying to scrape financial sites directly. They have sophisticated anti-bot protection. 

**Recommended approach:**
- Use **News API** as your primary source (reliable, legal, no blocks)
- Enable **SCRAPE_FULL_CONTENT** if you need full articles
- Keep **USE_DIRECT_SCRAPERS=false** unless you have specific needs
- Consider RSS feeds for additional sources

This gives you a robust, reliable news collection system! 🎯

