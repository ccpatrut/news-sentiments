"""Data processing module for transforming and storing news articles.

This module handles converting raw article data to DataFrames and saving to files.
Follows Single Responsibility Principle - only handles data processing and storage.
"""

import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime


class NewsDataProcessor:
    """Processor for transforming and storing news article data."""
    
    def __init__(self):
        """Initialize the news data processor."""
        pass
    
    def articles_to_dataframe(self, articles: List[Dict]) -> pd.DataFrame:
        """
        Convert raw article dictionaries to a pandas DataFrame.
        
        Args:
            articles: List of article dictionaries from News API
        
        Returns:
            pandas DataFrame with processed article data
        """
        if not articles:
            return pd.DataFrame()
        
        news_data = []
        for article in articles:
            source = article.get('source', {})
            news_data.append({
                'title': article.get('title'),
                'description': article.get('description'),
                'content': article.get('content'),
                'source': source.get('name') if isinstance(source, dict) else str(source),
                'author': article.get('author'),
                'published_at': article.get('publishedAt'),
                'url': article.get('url'),
            })
        
        return pd.DataFrame(news_data)
    
    def clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and deduplicate news DataFrame.
        
        Args:
            df: Raw news DataFrame
        
        Returns:
            Cleaned DataFrame with duplicates removed and sorted by date
        """
        if df.empty:
            return df
        
        # Remove duplicates based on title
        df = df.drop_duplicates(subset=['title'], keep='first')
        
        # Convert published_at to datetime
        df['published_at'] = pd.to_datetime(df['published_at'], errors='coerce')
        
        # Sort by publication date (newest first)
        df = df.sort_values('published_at', ascending=False)
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df
    
    def save_to_csv(
        self,
        df: pd.DataFrame,
        filename_prefix: str = 'news'
    ) -> str:
        """
        Save DataFrame to a timestamped CSV file.
        
        Args:
            df: DataFrame to save
            filename_prefix: Prefix for the output filename
        
        Returns:
            Path to the saved CSV file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'{filename_prefix}_{timestamp}.csv'
        df.to_csv(filename, index=False)
        return filename
    
    def get_statistics(self, df: pd.DataFrame) -> Dict:
        """
        Get statistics about the news DataFrame.
        
        Args:
            df: News DataFrame
        
        Returns:
            Dictionary with statistics
        """
        if df.empty:
            return {
                'total_articles': 0,
                'unique_sources': 0,
                'date_range': None,
            }
        
        return {
            'total_articles': len(df),
            'unique_sources': df['source'].nunique(),
            'sources': df['source'].value_counts().to_dict(),
            'date_range': {
                'earliest': df['published_at'].min(),
                'latest': df['published_at'].max(),
            } if 'published_at' in df.columns else None,
        }

