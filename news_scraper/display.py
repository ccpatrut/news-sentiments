"""Display utilities for presenting news data to the user.

This module handles all console output formatting and presentation.
Follows Single Responsibility Principle - only handles display/presentation.
"""

import pandas as pd
from typing import Dict


class NewsDisplay:
    """Display handler for news articles and statistics."""
    
    @staticmethod
    def print_header():
        """Print application header."""
        print("🗞️  News Scraper - Financial, Political & Macro News")
        print("=" * 60)
        print("Using News API (newsapi.org) - 1,000 requests/day free!")
    
    @staticmethod
    def print_config_missing_error():
        """Print error message for missing configuration."""
        print("\n❌ Error: NEWS_API_KEY environment variable not set")
        print("\nTo set your API key:")
        print("  1. Copy env.example to .env")
        print("  2. Edit .env and add your API key")
        print("\nGet your free API key at: https://newsapi.org/register")
        print("  - Sign up (no credit card required)")
        print("  - Get 1,000 requests/day for free")
        print("  - Access 30,000+ news sources")
    
    @staticmethod
    def print_scraping_notice(enabled: bool):
        """Print notice about full content scraping."""
        print("\n" + "=" * 60)
        if enabled:
            print("🕷️  Full content scraping: ENABLED")
            print("   This will take longer but provides complete articles")
        else:
            print("⚠️  News API provides truncated content on the free tier.")
            print("   Set SCRAPE_FULL_CONTENT=true in .env for full articles")
    
    @staticmethod
    def print_articles_summary(df: pd.DataFrame):
        """
        Print summary of fetched articles.
        
        Args:
            df: DataFrame containing articles
        """
        if df.empty:
            print("\n❌ No articles found")
            return
        
        print(f"\n📰 Total unique articles: {len(df)}")
        print("\n" + "=" * 60)
        print("\nLatest Headlines:")
        print("-" * 60)
        
        for idx, row in df.head(15).iterrows():
            NewsDisplay._print_article_summary(row)
    
    @staticmethod
    def _print_article_summary(row: pd.Series):
        """
        Print a single article summary.
        
        Args:
            row: DataFrame row containing article data
        """
        print(f"\n📌 {row['title']}")
        print(f"   Source: {row['source']} | Published: {row['published_at']}")
        
        if row['description'] and pd.notna(row['description']):
            desc = str(row['description'])[:200]
            print(f"   {desc}...")
        
        if row['author'] and pd.notna(row['author']):
            print(f"   Author: {row['author']}")
        
        if row['content'] and pd.notna(row['content']):
            content_len = len(str(row['content']))
            print(f"   Content length: {content_len} chars")
    
    @staticmethod
    def print_save_confirmation(filename: str, article_count: int):
        """
        Print confirmation of saved file.
        
        Args:
            filename: Name of saved file
            article_count: Number of articles saved
        """
        print(f"\n\n💾 Saved {article_count} articles to: {filename}")
        print(f"📊 Columns: title, description, content, source, author, published_at, url")
    
    @staticmethod
    def print_statistics(stats: Dict):
        """
        Print statistics about fetched articles.
        
        Args:
            stats: Dictionary containing statistics
        """
        print("\n" + "=" * 60)
        print("📈 Statistics:")
        print(f"   Total articles: {stats['total_articles']}")
        print(f"   Unique sources: {stats['unique_sources']}")
        
        if stats['date_range']:
            print(f"   Date range: {stats['date_range']['earliest']} to {stats['date_range']['latest']}")

