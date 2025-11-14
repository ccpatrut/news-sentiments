"""News fetchers for different categories and topics.

This module provides specialized fetchers for different news categories.
Follows Open/Closed Principle - open for extension, closed for modification.
Uses Strategy Pattern for different fetching strategies.
"""

from abc import ABC, abstractmethod
from typing import List, Dict
from .news_api_client import NewsAPIClient
from .web_scraper import ArticleScraper


class NewsCategory(ABC):
    """Abstract base class for news category fetchers (Strategy Pattern)."""
    
    def __init__(self, api_client: NewsAPIClient, scraper: ArticleScraper = None):
        """
        Initialize news category fetcher.
        
        Args:
            api_client: News API client instance
            scraper: Optional article scraper for full content
        """
        self.api_client = api_client
        self.scraper = scraper
    
    @abstractmethod
    def fetch(self, page_size: int) -> List[Dict]:
        """
        Fetch news articles for this category.
        
        Args:
            page_size: Number of articles to fetch
        
        Returns:
            List of article dictionaries
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Get the display name of this category."""
        pass
    
    @abstractmethod
    def get_emoji(self) -> str:
        """Get the emoji representing this category."""
        pass
    
    def _enrich_with_full_content(self, articles: List[Dict]) -> List[Dict]:
        """
        Enrich articles with full scraped content if scraper is available.
        
        Args:
            articles: List of articles with truncated content
        
        Returns:
            List of articles with full content
        """
        if not self.scraper or not articles:
            return articles
        
        total = len(articles)
        for idx, article in enumerate(articles):
            if idx % 10 == 0:
                print(f"   Scraping: {idx + 1}/{total}")
            
            url = article.get('url')
            if url:
                full_content = self.scraper.scrape(url)
                if full_content:
                    article['content'] = full_content
                self.scraper.wait()
        
        return articles


class FinancialNews(NewsCategory):
    """Fetcher for financial and business news."""
    
    def fetch(self, page_size: int = 100) -> List[Dict]:
        """Fetch financial and business news articles."""
        print(f"\n{self.get_emoji()} Fetching {self.get_name()}...")
        articles = self.api_client.fetch_top_headlines(
            category='business',
            page_size=page_size
        )
        print(f"✓ Found {len(articles)} articles")
        return articles
    
    def get_name(self) -> str:
        return "Financial/Business News"
    
    def get_emoji(self) -> str:
        return "📊"


class PoliticalNews(NewsCategory):
    """Fetcher for political news."""
    
    def fetch(self, page_size: int = 50) -> List[Dict]:
        """Fetch political news articles."""
        print(f"\n{self.get_emoji()} Fetching {self.get_name()}...")
        articles = self.api_client.fetch_top_headlines(
            query='politics OR election OR policy OR government',
            page_size=page_size
        )
        print(f"✓ Found {len(articles)} articles")
        return articles
    
    def get_name(self) -> str:
        return "Political News"
    
    def get_emoji(self) -> str:
        return "🏛️"


class MacroeconomicNews(NewsCategory):
    """Fetcher for macroeconomic news."""
    
    def fetch(self, page_size: int = 50) -> List[Dict]:
        """Fetch macroeconomic news articles."""
        print(f"\n{self.get_emoji()} Fetching {self.get_name()}...")
        articles = self.api_client.fetch_top_headlines(
            query='economy OR inflation OR "interest rates" OR "federal reserve" OR GDP OR unemployment',
            page_size=page_size
        )
        print(f"✓ Found {len(articles)} articles")
        return articles
    
    def get_name(self) -> str:
        return "Macroeconomic News"
    
    def get_emoji(self) -> str:
        return "💹"


class TechnologyNews(NewsCategory):
    """Fetcher for technology news."""
    
    def fetch(self, page_size: int = 50) -> List[Dict]:
        """Fetch technology news articles."""
        print(f"\n{self.get_emoji()} Fetching {self.get_name()}...")
        articles = self.api_client.fetch_top_headlines(
            category='technology',
            page_size=page_size
        )
        print(f"✓ Found {len(articles)} articles")
        return articles
    
    def get_name(self) -> str:
        return "Technology News"
    
    def get_emoji(self) -> str:
        return "💻"


class CryptocurrencyNews(NewsCategory):
    """Fetcher for cryptocurrency news."""
    
    def fetch(self, page_size: int = 30) -> List[Dict]:
        """Fetch cryptocurrency news articles."""
        print(f"\n{self.get_emoji()} Fetching {self.get_name()}...")
        articles = self.api_client.fetch_top_headlines(
            query='bitcoin OR ethereum OR cryptocurrency OR crypto OR blockchain',
            page_size=page_size
        )
        print(f"✓ Found {len(articles)} articles")
        return articles
    
    def get_name(self) -> str:
        return "Cryptocurrency News"
    
    def get_emoji(self) -> str:
        return "₿"


class EnergyNews(NewsCategory):
    """Fetcher for energy sector news."""
    
    def fetch(self, page_size: int = 30) -> List[Dict]:
        """Fetch energy sector news articles."""
        print(f"\n{self.get_emoji()} Fetching {self.get_name()}...")
        articles = self.api_client.fetch_top_headlines(
            query='"oil prices" OR "natural gas" OR energy OR renewable OR petroleum',
            page_size=page_size
        )
        print(f"✓ Found {len(articles)} articles")
        return articles
    
    def get_name(self) -> str:
        return "Energy News"
    
    def get_emoji(self) -> str:
        return "⚡"

