"""
Example: Custom news scraper configuration

This example shows how to customize the news scraper with:
- Additional news categories
- Custom sources
- Direct scrapers enabled
"""

from news_scraper.config import AppConfig
from news_scraper.app import NewsScraperApp
from news_scraper.news_fetchers import (
    TechnologyNews,
    CryptocurrencyNews,
    EnergyNews
)


def main():
    """Run custom news scraper with additional categories."""
    
    # Load configuration from .env
    config = AppConfig.from_env()
    config.validate()
    
    # Create application
    app = NewsScraperApp(config)
    
    # Add additional news categories beyond the defaults
    # (Default categories are: Financial, Political, Macroeconomic)
    
    print("\n🎯 Custom Configuration: Adding extra categories...")
    
    # Add Technology News
    app.add_category(TechnologyNews(app.api_client, app.scraper))
    
    # Add Cryptocurrency News  
    app.add_category(CryptocurrencyNews(app.api_client, app.scraper))
    
    # Add Energy News
    app.add_category(EnergyNews(app.api_client, app.scraper))
    
    # Enable direct scrapers (Investing.com, MarketWatch, etc.)
    # This adds news from financial sites without using News API quota
    app.enable_direct_scrapers(True)
    
    # Run the application
    app.run()
    
    print("\n✅ Custom scraper complete!")


if __name__ == "__main__":
    main()

