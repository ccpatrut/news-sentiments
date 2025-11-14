"""Configuration management for the news scraper application.

This module handles loading and validating configuration from environment variables.
Follows Single Responsibility Principle - only responsible for configuration.
"""

import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv


@dataclass
class AppConfig:
    """Application configuration container."""
    
    news_api_key: str
    scrape_full_content: bool = False
    use_direct_scrapers: bool = False
    use_reddit: bool = False
    reddit_client_id: Optional[str] = None
    reddit_client_secret: Optional[str] = None
    request_timeout: int = 10
    scrape_delay: float = 0.5
    
    @classmethod
    def from_env(cls) -> 'AppConfig':
        """
        Load configuration from environment variables.
        
        Returns:
            AppConfig instance with loaded configuration
            
        Raises:
            ValueError: If required configuration is missing
        """
        load_dotenv()
        
        news_api_key = os.getenv('NEWS_API_KEY')
        if not news_api_key:
            raise ValueError(
                "NEWS_API_KEY environment variable not set. "
                "Get your free API key at: https://newsapi.org/register"
            )
        
        scrape_full_content = os.getenv('SCRAPE_FULL_CONTENT', 'false').lower() == 'true'
        use_direct_scrapers = os.getenv('USE_DIRECT_SCRAPERS', 'false').lower() == 'true'
        use_reddit = os.getenv('USE_REDDIT', 'false').lower() == 'true'
        reddit_client_id = os.getenv('REDDIT_CLIENT_ID')
        reddit_client_secret = os.getenv('REDDIT_CLIENT_SECRET')
        request_timeout = int(os.getenv('REQUEST_TIMEOUT', '10'))
        scrape_delay = float(os.getenv('SCRAPE_DELAY', '0.5'))
        
        return cls(
            news_api_key=news_api_key,
            scrape_full_content=scrape_full_content,
            use_direct_scrapers=use_direct_scrapers,
            use_reddit=use_reddit,
            reddit_client_id=reddit_client_id,
            reddit_client_secret=reddit_client_secret,
            request_timeout=request_timeout,
            scrape_delay=scrape_delay
        )
    
    def validate(self) -> None:
        """Validate configuration values."""
        if not self.news_api_key:
            raise ValueError("NEWS_API_KEY cannot be empty")
        if self.request_timeout <= 0:
            raise ValueError("REQUEST_TIMEOUT must be positive")
        if self.scrape_delay < 0:
            raise ValueError("SCRAPE_DELAY cannot be negative")
        if self.use_reddit and (not self.reddit_client_id or not self.reddit_client_secret):
            raise ValueError(
                "Reddit credentials required when USE_REDDIT=true. "
                "Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in .env"
            )

