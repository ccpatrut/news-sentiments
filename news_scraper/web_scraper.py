"""Web scraper for extracting full article content from URLs.

This module provides functionality to scrape article content from web pages.
Follows Single Responsibility Principle - only handles web scraping.
"""

import requests
import time
from typing import Optional
from bs4 import BeautifulSoup


class ArticleScraper:
    """Web scraper for extracting article content from URLs."""
    
    USER_AGENT = (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/91.0.4472.124 Safari/537.36'
    )
    
    # HTML tags to remove from parsed content
    TAGS_TO_REMOVE = ["script", "style", "nav", "header", "footer", "aside"]
    
    # Common article container selectors (in order of preference)
    ARTICLE_SELECTORS = [
        'article',
        'main',
        'div[class*="article"]',
        'div[class*="content"]',
        'div[class*="story"]'
    ]
    
    def __init__(self, timeout: int = 10, delay: float = 0.5):
        """
        Initialize article scraper.
        
        Args:
            timeout: Request timeout in seconds
            delay: Delay between requests in seconds (be respectful to servers)
        """
        self.timeout = timeout
        self.delay = delay
    
    def scrape(self, url: str) -> Optional[str]:
        """
        Scrape full article content from a URL.
        
        Args:
            url: Article URL to scrape
        
        Returns:
            Full article text or None if failed
        """
        try:
            headers = {'User-Agent': self.USER_AGENT}
            response = requests.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            
            # Remove unwanted tags
            for tag in soup(self.TAGS_TO_REMOVE):
                tag.decompose()
            
            # Find article content
            article_content = self._find_article_content(soup)
            
            if article_content:
                # Extract all paragraphs
                paragraphs = article_content.find_all('p')
                text = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                return text if text else None
            
            return None
        
        except Exception as e:
            print(f"   Failed to scrape {url}: {str(e)[:50]}")
            return None
    
    def _find_article_content(self, soup: BeautifulSoup) -> Optional[BeautifulSoup]:
        """
        Find the main article content container in the parsed HTML.
        
        Args:
            soup: BeautifulSoup parsed HTML
        
        Returns:
            BeautifulSoup element containing article content or None
        """
        # Try common article selectors
        for selector in self.ARTICLE_SELECTORS:
            content = soup.select_one(selector)
            if content:
                return content
        
        # Fallback to body
        return soup.find('body')
    
    def wait(self) -> None:
        """Wait for the configured delay time (rate limiting)."""
        time.sleep(self.delay)

