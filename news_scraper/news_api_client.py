"""News API client for fetching news articles.

This module provides a client for interacting with the News API service.
Follows Single Responsibility Principle - only handles News API communication.
"""

import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class NewsAPIClient:
    """Client for News API (newsapi.org) service."""
    
    BASE_URL_HEADLINES = "https://newsapi.org/v2/top-headlines"
    BASE_URL_EVERYTHING = "https://newsapi.org/v2/everything"
    
    def __init__(self, api_key: str):
        """
        Initialize News API client.
        
        Args:
            api_key: News API authentication key
        """
        self.api_key = api_key
    
    def fetch_top_headlines(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        language: str = 'en',
        page_size: int = 100
    ) -> List[Dict]:
        """
        Fetch top headlines from News API.
        
        Args:
            query: Search keywords (e.g., 'stocks OR markets')
            category: Category (business, entertainment, general, health, science, sports, technology)
            language: Language code (default: 'en')
            page_size: Number of results (max 100)
        
        Returns:
            List of article dictionaries
            
        Raises:
            requests.exceptions.RequestException: If API request fails
        """
        params = {
            'apiKey': self.api_key,
            'language': language,
            'pageSize': page_size,
        }
        
        if category:
            params['category'] = category
        
        if query:
            params['q'] = query
        
        try:
            response = requests.get(self.BASE_URL_HEADLINES, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] == 'ok':
                print(f"   API Status: {data['totalResults']} total results available")
                return data['articles']
            else:
                print(f"   Error: {data.get('message', 'Unknown error')}")
                return []
        
        except requests.exceptions.RequestException as e:
            print(f"   Request failed: {e}")
            return []
    
    def fetch_everything(
        self,
        query: str,
        language: str = 'en',
        from_date: Optional[datetime] = None,
        page_size: int = 100
    ) -> List[Dict]:
        """
        Fetch news using the 'everything' endpoint for comprehensive search.
        
        Args:
            query: Search keywords with operators (e.g., 'inflation AND economy')
            language: Language code (default: 'en')
            from_date: Start date for articles (default: 7 days ago)
            page_size: Number of results (max 100)
        
        Returns:
            List of article dictionaries
            
        Raises:
            requests.exceptions.RequestException: If API request fails
        """
        if from_date is None:
            from_date = datetime.now() - timedelta(days=7)
        
        params = {
            'apiKey': self.api_key,
            'q': query,
            'language': language,
            'from': from_date.strftime('%Y-%m-%d'),
            'sortBy': 'publishedAt',
            'pageSize': page_size,
        }
        
        try:
            response = requests.get(self.BASE_URL_EVERYTHING, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data['status'] == 'ok':
                print(f"   API Status: {data['totalResults']} total results available")
                return data['articles']
            else:
                print(f"   Error: {data.get('message', 'Unknown error')}")
                return []
        
        except requests.exceptions.RequestException as e:
            print(f"   Request failed: {e}")
            return []

