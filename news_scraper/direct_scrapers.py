"""Direct scrapers for financial news websites.

This module provides scrapers for financial news sites like Investing.com, Bloomberg, etc.
These scrapers fetch news directly from the websites without requiring an API.
Follows Open/Closed Principle - easy to add new scrapers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import time


class DirectNewsScraper(ABC):
    """Abstract base class for direct website news scrapers."""
    
    USER_AGENT = (
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )
    
    def __init__(self, timeout: int = 15, delay: float = 1.0):
        """
        Initialize scraper.
        
        Args:
            timeout: Request timeout in seconds
            delay: Delay between requests (be respectful to servers)
        """
        self.timeout = timeout
        self.delay = delay
        self.session = requests.Session()
        # More comprehensive headers to appear like a real browser
        self.session.headers.update({
            'User-Agent': self.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    @abstractmethod
    def fetch_news(self, limit: int = 50) -> List[Dict]:
        """
        Fetch news articles from the website.
        
        Args:
            limit: Maximum number of articles to fetch
        
        Returns:
            List of article dictionaries with keys:
                - title: Article title
                - description: Article summary
                - url: Article URL
                - published_at: Publication date (ISO format)
                - source: Source name
        """
        pass
    
    @abstractmethod
    def get_source_name(self) -> str:
        """Get the name of this news source."""
        pass
    
    def _get_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch and parse a web page.
        
        Args:
            url: URL to fetch
        
        Returns:
            BeautifulSoup object or None if failed
        """
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            
            # Check for common blocking status codes
            if response.status_code == 403:
                print(f"   ⚠️  Access forbidden (403) - Site may be blocking scrapers: {url}")
                return None
            elif response.status_code == 429:
                print(f"   ⚠️  Rate limited (429) - Too many requests: {url}")
                return None
            
            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')
            
        except requests.exceptions.HTTPError as e:
            print(f"   ⚠️  HTTP Error {e.response.status_code}: {url}")
            return None
        except requests.exceptions.Timeout:
            print(f"   ⚠️  Timeout: {url}")
            return None
        except requests.exceptions.ConnectionError:
            print(f"   ⚠️  Connection error: {url}")
            return None
        except Exception as e:
            print(f"   ⚠️  Error: {str(e)[:50]}")
            return None
    
    def wait(self):
        """Wait for configured delay (rate limiting)."""
        time.sleep(self.delay)


class InvestingComScraper(DirectNewsScraper):
    """Scraper for Investing.com financial news."""
    
    BASE_URL = "https://www.investing.com"
    NEWS_URL = "https://www.investing.com/news/stock-market-news"
    
    def fetch_news(self, limit: int = 50) -> List[Dict]:
        """Fetch news from Investing.com."""
        print(f"\n💰 Fetching news from {self.get_source_name()}...")
        
        soup = self._get_page(self.NEWS_URL)
        if not soup:
            return []
        
        articles = []
        
        # Find article containers (Investing.com structure)
        article_elements = soup.find_all('article', class_='js-article-item', limit=limit)
        
        for article_elem in article_elements:
            try:
                article_data = self._parse_article(article_elem)
                if article_data:
                    articles.append(article_data)
            except Exception as e:
                print(f"   Error parsing article: {str(e)[:50]}")
                continue
        
        print(f"✓ Found {len(articles)} articles from {self.get_source_name()}")
        return articles
    
    def _parse_article(self, article_elem) -> Optional[Dict]:
        """Parse a single article element."""
        # Title and URL
        title_elem = article_elem.find('a', class_='title')
        if not title_elem:
            return None
        
        title = title_elem.get_text(strip=True)
        url = title_elem.get('href', '')
        if url and not url.startswith('http'):
            url = self.BASE_URL + url
        
        # Description
        desc_elem = article_elem.find('p')
        description = desc_elem.get_text(strip=True) if desc_elem else ""
        
        # Date
        date_elem = article_elem.find('time')
        published_at = date_elem.get('datetime') if date_elem else datetime.now().isoformat()
        
        return {
            'title': title,
            'description': description,
            'url': url,
            'published_at': published_at,
            'source': self.get_source_name(),
            'author': None,
            'content': description,
        }
    
    def get_source_name(self) -> str:
        return "Investing.com"


class MarketWatchScraper(DirectNewsScraper):
    """Scraper for MarketWatch financial news."""
    
    BASE_URL = "https://www.marketwatch.com"
    NEWS_URL = "https://www.marketwatch.com/latest-news"
    
    def fetch_news(self, limit: int = 50) -> List[Dict]:
        """Fetch news from MarketWatch."""
        print(f"\n📈 Fetching news from {self.get_source_name()}...")
        
        soup = self._get_page(self.NEWS_URL)
        if not soup:
            return []
        
        articles = []
        
        # Find article containers
        article_elements = soup.find_all('div', class_='article__content')[:limit]
        
        for article_elem in article_elements:
            try:
                article_data = self._parse_article(article_elem)
                if article_data:
                    articles.append(article_data)
            except Exception as e:
                print(f"   Error parsing article: {str(e)[:50]}")
                continue
        
        print(f"✓ Found {len(articles)} articles from {self.get_source_name()}")
        return articles
    
    def _parse_article(self, article_elem) -> Optional[Dict]:
        """Parse a single article element."""
        # Title and URL
        title_elem = article_elem.find('a', class_='link')
        if not title_elem:
            return None
        
        title = title_elem.get_text(strip=True)
        url = title_elem.get('href', '')
        
        # Description
        desc_elem = article_elem.find('p', class_='article__summary')
        description = desc_elem.get_text(strip=True) if desc_elem else ""
        
        # Date
        date_elem = article_elem.find('span', class_='article__timestamp')
        published_at = date_elem.get_text(strip=True) if date_elem else ""
        
        return {
            'title': title,
            'description': description,
            'url': url,
            'published_at': published_at or datetime.now().isoformat(),
            'source': self.get_source_name(),
            'author': None,
            'content': description,
        }
    
    def get_source_name(self) -> str:
        return "MarketWatch"


class YahooFinanceScraper(DirectNewsScraper):
    """Scraper for Yahoo Finance news."""
    
    NEWS_URL = "https://finance.yahoo.com/news"
    
    def fetch_news(self, limit: int = 50) -> List[Dict]:
        """Fetch news from Yahoo Finance."""
        print(f"\n📊 Fetching news from {self.get_source_name()}...")
        
        soup = self._get_page(self.NEWS_URL)
        if not soup:
            return []
        
        articles = []
        
        # Find article streams
        article_elements = soup.find_all('li', class_='js-stream-content')[:limit]
        
        for article_elem in article_elements:
            try:
                article_data = self._parse_article(article_elem)
                if article_data:
                    articles.append(article_data)
            except Exception as e:
                print(f"   Error parsing article: {str(e)[:50]}")
                continue
        
        print(f"✓ Found {len(articles)} articles from {self.get_source_name()}")
        return articles
    
    def _parse_article(self, article_elem) -> Optional[Dict]:
        """Parse a single article element."""
        # Title and URL
        title_elem = article_elem.find('h3')
        if not title_elem:
            return None
        
        link_elem = title_elem.find('a')
        if not link_elem:
            return None
        
        title = link_elem.get_text(strip=True)
        url = link_elem.get('href', '')
        if url and not url.startswith('http'):
            url = "https://finance.yahoo.com" + url
        
        # Description
        desc_elem = article_elem.find('p')
        description = desc_elem.get_text(strip=True) if desc_elem else ""
        
        # Date
        date_elem = article_elem.find('time')
        published_at = date_elem.get('datetime') if date_elem else datetime.now().isoformat()
        
        return {
            'title': title,
            'description': description,
            'url': url,
            'published_at': published_at,
            'source': self.get_source_name(),
            'author': None,
            'content': description,
        }
    
    def get_source_name(self) -> str:
        return "Yahoo Finance"


class ReutersFinanceScraper(DirectNewsScraper):
    """Scraper for Reuters Business/Finance news."""
    
    NEWS_URL = "https://www.reuters.com/business/finance"
    
    def fetch_news(self, limit: int = 50) -> List[Dict]:
        """Fetch news from Reuters."""
        print(f"\n🌐 Fetching news from {self.get_source_name()}...")
        
        soup = self._get_page(self.NEWS_URL)
        if not soup:
            return []
        
        articles = []
        
        # Find article containers
        article_elements = soup.find_all('article', limit=limit)
        
        for article_elem in article_elements:
            try:
                article_data = self._parse_article(article_elem)
                if article_data:
                    articles.append(article_data)
            except Exception as e:
                continue
        
        print(f"✓ Found {len(articles)} articles from {self.get_source_name()}")
        return articles
    
    def _parse_article(self, article_elem) -> Optional[Dict]:
        """Parse a single article element."""
        # Title and URL
        link_elem = article_elem.find('a', attrs={'data-testid': 'Heading'})
        if not link_elem:
            return None
        
        title = link_elem.get_text(strip=True)
        url = link_elem.get('href', '')
        if url and not url.startswith('http'):
            url = "https://www.reuters.com" + url
        
        # Description
        desc_elem = article_elem.find('p', attrs={'data-testid': 'Body'})
        description = desc_elem.get_text(strip=True) if desc_elem else ""
        
        # Date
        date_elem = article_elem.find('time')
        published_at = date_elem.get('datetime') if date_elem else datetime.now().isoformat()
        
        return {
            'title': title,
            'description': description,
            'url': url,
            'published_at': published_at,
            'source': self.get_source_name(),
            'author': None,
            'content': description,
        }
    
    def get_source_name(self) -> str:
        return "Reuters Finance"

