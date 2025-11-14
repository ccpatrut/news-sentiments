import os
import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def fetch_news_api(api_key, query=None, category=None, language='en', page_size=100):
    """
    Fetch news from News API (newsapi.org)
    
    Args:
        api_key: Your News API key
        query: Search keywords (e.g., 'stocks OR markets OR economy')
        category: Category (business, entertainment, general, health, science, sports, technology)
        language: Language code (default: 'en')
        page_size: Number of results (max 100)
    
    Returns:
        List of news articles
    """
    base_url = "https://newsapi.org/v2/top-headlines"
    
    params = {
        'apiKey': api_key,
        'language': language,
        'pageSize': page_size,
    }
    
    if category:
        params['category'] = category
    
    if query:
        params['q'] = query
    
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data['status'] == 'ok':
            print(f"   API Status: {data['totalResults']} total results available")
            return data['articles']
        else:
            print(f"Error: {data.get('message', 'Unknown error')}")
            return []
    
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return []


def fetch_everything_news_api(api_key, query, language='en', page_size=100):
    """
    Fetch news using News API's 'everything' endpoint for more comprehensive search
    Note: Free tier has 1 month delay on articles
    
    Args:
        api_key: Your News API key
        query: Search keywords with operators (e.g., 'inflation AND economy')
        language: Language code (default: 'en')
        page_size: Number of results (max 100)
    
    Returns:
        List of news articles
    """
    base_url = "https://newsapi.org/v2/everything"
    
    # Get news from last 7 days
    from_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    
    params = {
        'apiKey': api_key,
        'q': query,
        'language': language,
        'from': from_date,
        'sortBy': 'publishedAt',
        'pageSize': page_size,
    }
    
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data['status'] == 'ok':
            print(f"   API Status: {data['totalResults']} total results available")
            return data['articles']
        else:
            print(f"Error: {data.get('message', 'Unknown error')}")
            return []
    
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return []


def format_news_dataframe(articles):
    """Convert news articles to a pandas DataFrame"""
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
    
    df = pd.DataFrame(news_data)
    return df


def main():
    print("🗞️  News Scraper - Financial, Political & Macro News")
    print("=" * 60)
    print("Using News API (newsapi.org) - 1,000 requests/day free!")
    
    # Get API key from environment variable
    api_key = os.getenv('NEWS_API_KEY')
    
    if not api_key:
        print("\n❌ Error: NEWS_API_KEY environment variable not set")
        print("\nTo set your API key:")
        print("  export NEWS_API_KEY='your_api_key_here'")
        print("\nGet your free API key at: https://newsapi.org/register")
        print("  - Sign up (no credit card required)")
        print("  - Get 1,000 requests/day for free")
        print("  - Access 30,000+ news sources")
        return
    
    all_articles = []
    
    print("\n📊 Fetching Financial/Business News...")
    financial_news = fetch_news_api(
        api_key=api_key,
        category='business',
        page_size=100
    )
    print(f"✓ Found {len(financial_news)} business articles")
    all_articles.extend(financial_news)
    
    print("\n🏛️  Fetching Political News...")
    # Note: News API doesn't have a 'politics' category, so we search within general news
    political_news = fetch_news_api(
        api_key=api_key,
        query='politics OR election OR policy OR government',
        page_size=50
    )
    print(f"✓ Found {len(political_news)} political articles")
    all_articles.extend(political_news)
    
    print("\n💹 Fetching Macroeconomic News...")
    macro_news = fetch_news_api(
        api_key=api_key,
        query='economy OR inflation OR "interest rates" OR "federal reserve" OR GDP OR unemployment',
        page_size=50
    )
    print(f"✓ Found {len(macro_news)} macroeconomic articles")
    all_articles.extend(macro_news)
    
    if all_articles:
        df = format_news_dataframe(all_articles)
        
        # Remove duplicates based on title
        df = df.drop_duplicates(subset=['title'], keep='first')
        
        # Sort by publication date
        df['published_at'] = pd.to_datetime(df['published_at'])
        df = df.sort_values('published_at', ascending=False)
        
        print(f"\n📰 Total unique articles: {len(df)}")
        print("\n" + "=" * 60)
        print("\nLatest Headlines:")
        print("-" * 60)
        
        for idx, row in df.head(15).iterrows():
            print(f"\n📌 {row['title']}")
            print(f"   Source: {row['source']} | Published: {row['published_at']}")
            if row['description'] and pd.notna(row['description']):
                desc = str(row['description'])[:200]
                print(f"   {desc}...")
            if row['author'] and pd.notna(row['author']):
                print(f"   Author: {row['author']}")
        
        # Save to CSV
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'news_{timestamp}.csv'
        df.to_csv(filename, index=False)
        print(f"\n\n💾 Saved {len(df)} articles to: {filename}")
        print(f"📊 Columns: title, description, content, source, author, published_at, url")
    else:
        print("\n❌ No articles found")


if __name__ == "__main__":
    main()
