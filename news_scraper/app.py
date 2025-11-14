"""Main application orchestrator for the news scraper.

This module coordinates all components and manages the application flow.
Follows Dependency Injection and uses composition over inheritance.
"""

from typing import List
from .config import AppConfig
from .news_api_client import NewsAPIClient
from .web_scraper import ArticleScraper
from .news_fetchers import NewsCategory, FinancialNews, PoliticalNews, MacroeconomicNews
from .data_processor import NewsDataProcessor
from .display import NewsDisplay
from .direct_scrapers import (
    InvestingComScraper,
    MarketWatchScraper,
    YahooFinanceScraper,
    ReutersFinanceScraper
)
from .reddit_scraper import RedditFinanceScraper, RedditDataAggregator


class NewsScraperApp:
    """
    Main application orchestrator for news scraping.
    
    Coordinates all components using dependency injection and composition.
    """
    
    def __init__(self, config: AppConfig):
        """
        Initialize the news scraper application.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.display = NewsDisplay()
        
        # Initialize components with dependency injection
        self.api_client = NewsAPIClient(config.news_api_key)
        
        self.scraper = None
        if config.scrape_full_content:
            self.scraper = ArticleScraper(
                timeout=config.request_timeout,
                delay=config.scrape_delay
            )
        
        self.data_processor = NewsDataProcessor()
        
        # Initialize news category fetchers (Strategy Pattern)
        self.categories: List[NewsCategory] = [
            FinancialNews(self.api_client, self.scraper),
            PoliticalNews(self.api_client, self.scraper),
            MacroeconomicNews(self.api_client, self.scraper),
        ]
        
        # Initialize direct scrapers (optional, no API key needed)
        self.direct_scrapers = [
            InvestingComScraper(),
            MarketWatchScraper(),
            YahooFinanceScraper(),
            ReutersFinanceScraper(),
        ]
        
        # Flag to enable/disable direct scrapers (from config)
        self.use_direct_scrapers = config.use_direct_scrapers
        
        # Initialize Reddit scraper if enabled
        self.reddit_scraper = None
        if config.use_reddit and config.reddit_client_id and config.reddit_client_secret:
            self.reddit_scraper = RedditFinanceScraper(
                client_id=config.reddit_client_id,
                client_secret=config.reddit_client_secret
            )
    
    def run(self):
        """Execute the main application workflow."""
        try:
            # Display header
            self.display.print_header()
            self.display.print_scraping_notice(self.config.scrape_full_content)
            
            # Fetch news from all categories
            all_articles = self._fetch_all_news()
            
            # Fetch Reddit data if enabled
            reddit_df = None
            if self.reddit_scraper:
                reddit_df = self._fetch_reddit_data()
            
            if not all_articles and (reddit_df is None or reddit_df.empty):
                print("\n❌ No articles or Reddit posts found")
                return
            
            # Process news data
            df = self._process_news_data(all_articles) if all_articles else None
            
            # Display and save news results
            if df is not None and not df.empty:
                self.display.print_articles_summary(df)
                filename = self.data_processor.save_to_csv(df)
                self.display.print_save_confirmation(filename, len(df))
                stats = self.data_processor.get_statistics(df)
                self.display.print_statistics(stats)
            
            # Display and save Reddit results
            if reddit_df is not None and not reddit_df.empty:
                self._display_reddit_results(reddit_df)
            
        except Exception as e:
            print(f"\n❌ Application error: {e}")
            raise
    
    def _fetch_all_news(self) -> List[dict]:
        """
        Fetch news from all configured categories.
        
        Returns:
            List of all fetched articles
        """
        all_articles = []
        
        # Fetch from News API categories
        for category in self.categories:
            articles = category.fetch(page_size=self._get_page_size_for_category(category))
            all_articles.extend(articles)
        
        # Optionally fetch from direct scrapers
        if self.use_direct_scrapers:
            print("\n" + "=" * 60)
            print("📰 Fetching from direct sources (experimental)...")
            print("⚠️  Note: Some sites may block automated access")
            for scraper in self.direct_scrapers:
                try:
                    articles = scraper.fetch_news(limit=30)
                    if articles:
                        all_articles.extend(articles)
                    scraper.wait()
                except Exception as e:
                    print(f"   ⚠️  {scraper.get_source_name()} failed: {str(e)[:50]}")
        
        return all_articles
    
    def _get_page_size_for_category(self, category: NewsCategory) -> int:
        """
        Determine appropriate page size for a category.
        
        Args:
            category: News category
        
        Returns:
            Page size for API request
        """
        # Could be made configurable in the future
        category_defaults = {
            'Financial/Business News': 100,
            'Political News': 50,
            'Macroeconomic News': 50,
        }
        return category_defaults.get(category.get_name(), 50)
    
    def _process_news_data(self, articles: List[dict]):
        """
        Process raw articles into a clean DataFrame.
        
        Args:
            articles: Raw article dictionaries
        
        Returns:
            Processed pandas DataFrame
        """
        df = self.data_processor.articles_to_dataframe(articles)
        df = self.data_processor.clean_dataframe(df)
        return df
    
    def add_category(self, category: NewsCategory):
        """
        Add a new news category to fetch (Open/Closed Principle).
        
        Args:
            category: News category fetcher to add
        """
        self.categories.append(category)
    
    def enable_direct_scrapers(self, enabled: bool = True):
        """
        Enable or disable direct website scrapers.
        
        Args:
            enabled: True to enable direct scrapers, False to disable
        """
        self.use_direct_scrapers = enabled
    
    def _fetch_reddit_data(self):
        """Fetch and process Reddit financial discussions."""
        import pandas as pd
        
        print("\n" + "=" * 60)
        print("🤖 Fetching Reddit Financial Discussions...")
        
        # Subreddits focused on financial engineering and trading
        financial_subreddits = [
            'algotrading',
            'wallstreetbets',
            'stocks',
            'investing',
            'options',
            'SecurityAnalysis',
        ]
        
        # Fetch hot posts from financial subreddits
        posts = self.reddit_scraper.fetch_multiple_subreddits(
            financial_subreddits,
            limit_per_sub=20,
            time_filter='day',
            sort_by='hot'
        )
        
        if not posts:
            print("   No Reddit posts found")
            return None
        
        print(f"✓ Found {len(posts)} Reddit posts")
        
        # Calculate sentiment metrics
        aggregator = RedditDataAggregator()
        sentiment = aggregator.calculate_sentiment_score(posts)
        
        print(f"\n📊 Reddit Sentiment Metrics:")
        print(f"   Total posts: {sentiment['total_posts']}")
        print(f"   Average score: {sentiment['average_score']}")
        print(f"   Average upvote ratio: {sentiment['average_upvote_ratio']}")
        print(f"   Total comments: {sentiment['total_comments']}")
        
        # Convert to DataFrame
        df = pd.DataFrame(posts)
        
        # Save to CSV
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'reddit_posts_{timestamp}.csv'
        df.to_csv(filename, index=False)
        print(f"\n💾 Saved Reddit posts to: {filename}")
        
        return df
    
    def _display_reddit_results(self, df):
        """Display Reddit post summary."""
        print("\n" + "=" * 60)
        print("🔥 Top Reddit Posts by Engagement:")
        print("-" * 60)
        
        # Sort by engagement (score + comments)
        df['engagement'] = df['score'] + (df['num_comments'] * 2)
        top_posts = df.nlargest(10, 'engagement')
        
        for idx, row in top_posts.iterrows():
            print(f"\n📌 r/{row['subreddit']}: {row['title'][:80]}...")
            print(f"   Score: {row['score']} | Comments: {row['num_comments']} | "
                  f"Upvote Ratio: {row['upvote_ratio']:.2f}")
            print(f"   URL: {row['url']}")

