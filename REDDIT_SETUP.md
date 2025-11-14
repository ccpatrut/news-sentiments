# Reddit Integration Setup Guide

This guide will help you set up Reddit API access to fetch financial discussions, complaints, and sentiment data from relevant subreddits.

## Why Use Reddit Data?

Reddit provides valuable insights for financial analysis:

- 💬 **Retail Investor Sentiment** - See what retail investors are discussing
- 📊 **Trending Tickers** - Identify stocks gaining attention
- 🔥 **Complaints & Issues** - Track company-specific problems
- 📈 **Market Sentiment** - Gauge overall market mood
- 🎯 **Early Warnings** - Spot potential issues before mainstream news

## Quick Setup (5 minutes)

### Step 1: Create a Reddit App

1. Go to [https://www.reddit.com/prefs/apps](https://www.reddit.com/prefs/apps)
2. Scroll to bottom and click **"create another app..."** or **"are you a developer? create an app..."**
3. Fill out the form:
   - **name**: `NewsScraperBot` (or any name you like)
   - **App type**: Select **"script"**
   - **description**: `Personal news scraper for financial data`
   - **about url**: Leave blank
   - **redirect uri**: `http://localhost:8080` (required but not used)
4. Click **"create app"**

### Step 2: Get Your Credentials

After creating the app, you'll see:

```
personal use script
<YOUR_CLIENT_ID>      ← This is your CLIENT_ID (random string under "personal use script")

secret
<YOUR_CLIENT_SECRET>  ← This is your CLIENT_SECRET
```

**Example:**
- CLIENT_ID might look like: `a1B2c3D4e5F6g7`
- CLIENT_SECRET might look like: `xYz123AbC456DeF789`

### Step 3: Add to Your .env File

```env
USE_REDDIT=true
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
```

### Step 4: Run the Scraper

```bash
uv sync  # Install PRAW dependency
uv run news_scraper
```

You're done! 🎉

## What Data You'll Get

### Subreddits Monitored

By default, the scraper fetches from these financial subreddits:

| Subreddit | Focus | Typical Content |
|-----------|-------|-----------------|
| **r/algotrading** | Algorithmic trading | Strategy discussions, backtesting, APIs |
| **r/wallstreetbets** | High-risk trades | Meme stocks, options, YOLOs |
| **r/stocks** | Stock market | General stock discussions, DD |
| **r/investing** | Long-term investing | Portfolio strategy, ETFs, bonds |
| **r/options** | Options trading | Option strategies, Greeks, analysis |
| **r/SecurityAnalysis** | Fundamental analysis | Deep value investing, analysis |

### Data Fields Collected

For each post:
- `title` - Post title
- `subreddit` - Which subreddit it's from
- `author` - Username (for tracking influential users)
- `score` - Upvotes minus downvotes
- `upvote_ratio` - % of upvotes (sentiment indicator)
- `num_comments` - Number of comments (engagement metric)
- `created_utc` - When posted
- `url` - Link to the post
- `selftext` - Post body text
- `link_flair_text` - Post category/flair

### Output Files

```
reddit_posts_20251114_153045.csv  ← All Reddit posts with full data
```

## Use Cases

### 1. Stock Sentiment Analysis

Track what people are saying about specific stocks:

```python
from news_scraper.reddit_scraper import RedditFinanceScraper

scraper = RedditFinanceScraper(client_id, client_secret)

# Search for Tesla discussions
tesla_posts = scraper.search_posts(
    query='Tesla OR TSLA',
    subreddit_names=['stocks', 'investing', 'wallstreetbets'],
    time_filter='week'
)

print(f"Found {len(tesla_posts)} posts about Tesla")
```

### 2. Trending Tickers

Find which stocks are getting the most attention:

```python
# Get trending tickers from wallstreetbets
tickers = scraper.get_trending_tickers(
    subreddit_names=['wallstreetbets', 'stocks'],
    limit=100
)

print("Top 10 trending tickers:")
for ticker, count in list(tickers.items())[:10]:
    print(f"  ${ticker}: {count} mentions")
```

### 3. Complaints & Issues

Track negative sentiment about companies:

```python
from news_scraper.reddit_scraper import RedditDataAggregator

# Search for complaints
complaint_posts = scraper.search_posts(
    query='problem OR issue OR complaint OR broken OR fail',
    subreddit_names=['investing', 'stocks'],
    time_filter='week'
)

# Filter by keywords
aggregator = RedditDataAggregator()
company_issues = aggregator.filter_by_keywords(
    complaint_posts,
    keywords=['Apple', 'Tesla', 'Amazon', 'Microsoft']
)
```

### 4. Sentiment Metrics

Calculate overall market sentiment:

```python
aggregator = RedditDataAggregator()

posts = scraper.fetch_multiple_subreddits(
    ['stocks', 'investing', 'wallstreetbets'],
    limit_per_sub=50
)

sentiment = aggregator.calculate_sentiment_score(posts)

print(f"Average score: {sentiment['average_score']}")
print(f"Average upvote ratio: {sentiment['average_upvote_ratio']}")
print(f"Engagement: {sentiment['total_comments']} comments")
```

## API Limits

Reddit API limits (free tier):

- ✅ **60 requests per minute**
- ✅ **Unlimited requests per day**
- ✅ **Read-only access** (no posting)
- ✅ **Historical data** (no time limits)

Our scraper includes automatic rate limiting (1 second delay between requests) to stay well within limits.

## Advanced Configuration

### Custom Subreddit List

Edit `news_scraper/app.py`:

```python
financial_subreddits = [
    'algotrading',
    'wallstreetbets',
    'stocks',
    'investing',
    'options',
    'SecurityAnalysis',
    'FinancialPlanning',  # Add your own
    'personalfinance',    # Add your own
]
```

### Adjust Fetch Limits

```python
posts = self.reddit_scraper.fetch_multiple_subreddits(
    financial_subreddits,
    limit_per_sub=50,  # Increase for more data
    time_filter='week',  # 'hour', 'day', 'week', 'month', 'year', 'all'
    sort_by='top'  # 'hot', 'new', 'top', 'rising'
)
```

### Get Post Comments

For deep sentiment analysis:

```python
# Get a post with its comments
post_with_comments = scraper.get_post_with_comments(
    post_id='abc123',
    comment_limit=100
)

for comment in post_with_comments['comments']:
    print(f"{comment['author']}: {comment['body'][:50]}...")
    print(f"Score: {comment['score']}")
```

## Privacy & Ethics

⚠️ **Important Considerations:**

1. **Public Data Only**: We only access publicly available posts
2. **Read-Only**: No posting, voting, or interaction
3. **Rate Limiting**: Respectful delays between requests
4. **No Personal Data**: Don't track or store private user info
5. **Reddit ToS**: Comply with [Reddit's terms](https://www.redditinc.com/policies/user-agreement)
6. **Use Responsibly**: Don't manipulate markets or spread misinformation

## Troubleshooting

### "401: Unauthorized"
- Check your CLIENT_ID and CLIENT_SECRET are correct
- Make sure they're in your `.env` file
- Try creating a new Reddit app

### "429: Too Many Requests"
- You're hitting rate limits
- Increase SCRAPE_DELAY in .env
- Reduce limit_per_sub parameter

### No Posts Returned
- Subreddit might be private or banned
- Try different subreddits
- Check time_filter (some subs have less activity)

### "prawcore.exceptions.ResponseException"
- Reddit API might be down
- Check [Reddit status](https://www.redditstatus.com/)
- Wait and try again later

## Example: Complete Workflow

```python
from news_scraper.config import AppConfig
from news_scraper.reddit_scraper import RedditFinanceScraper, RedditDataAggregator
import pandas as pd

# Load config
config = AppConfig.from_env()

# Initialize
scraper = RedditFinanceScraper(
    config.reddit_client_id,
    config.reddit_client_secret
)
aggregator = RedditDataAggregator()

# 1. Get hot posts from trading subs
posts = scraper.fetch_multiple_subreddits(
    ['algotrading', 'stocks', 'options'],
    limit_per_sub=30,
    sort_by='hot'
)

# 2. Calculate sentiment
sentiment = aggregator.calculate_sentiment_score(posts)
print(f"Market Sentiment Score: {sentiment['average_score']}")

# 3. Get trending tickers
tickers = scraper.get_trending_tickers()
print("Top 10 tickers:", list(tickers.items())[:10])

# 4. Search for specific topics
inflation_posts = scraper.search_posts(
    query='inflation OR CPI OR "interest rates"',
    time_filter='week'
)
print(f"Found {len(inflation_posts)} posts about inflation")

# 5. Save to CSV
df = pd.DataFrame(posts)
df.to_csv('reddit_analysis.csv', index=False)
```

## Resources

- [Reddit API Documentation](https://www.reddit.com/dev/api)
- [PRAW Documentation](https://praw.readthedocs.io/)
- [Reddit App Preferences](https://www.reddit.com/prefs/apps)
- [Reddit ToS](https://www.redditinc.com/policies/user-agreement)

## Tips for Financial Analysis

1. **Cross-reference with news**: Compare Reddit sentiment with news headlines
2. **Track over time**: Monitor sentiment changes day-by-day
3. **Watch comment volume**: Sudden spikes often precede price movements
4. **Filter noise**: WSB can be memey - combine with serious subs
5. **Look for DD**: Posts tagged "Due Diligence" often have quality analysis
6. **Monitor upvote ratio**: < 0.7 often indicates controversial/risky topics

Happy scraping! 🚀

