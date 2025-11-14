"""Reddit scraper for financial discussions and sentiment analysis.

This module provides functionality to scrape Reddit posts and comments from
financial subreddits for sentiment analysis and trend detection.
"""

import praw
from typing import List, Dict, Optional
from datetime import datetime, timezone
import time


class RedditFinanceScraper:
    """
    Scraper for financial discussions on Reddit.
    
    Supports fetching posts from financial subreddits with filtering options.
    """
    
    # Popular financial/trading subreddits
    FINANCIAL_SUBREDDITS = [
        'wallstreetbets',
        'stocks',
        'investing',
        'options',
        'algotrading',
        'financialindependence',
        'SecurityAnalysis',
        'economics',
        'CryptoCurrency',
        'FinancialPlanning',
    ]
    
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        user_agent: str = 'NewsScraperBot/1.0'
    ):
        """
        Initialize Reddit scraper.
        
        Args:
            client_id: Reddit API client ID
            client_secret: Reddit API client secret
            user_agent: User agent string
        """
        self.reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )
        self.reddit.read_only = True
    
    def fetch_subreddit_posts(
        self,
        subreddit_name: str,
        limit: int = 50,
        time_filter: str = 'day',
        sort_by: str = 'hot'
    ) -> List[Dict]:
        """
        Fetch posts from a specific subreddit.
        
        Args:
            subreddit_name: Name of the subreddit (without r/)
            limit: Maximum number of posts to fetch
            time_filter: Time filter ('hour', 'day', 'week', 'month', 'year', 'all')
            sort_by: Sort method ('hot', 'new', 'top', 'rising')
        
        Returns:
            List of post dictionaries
        """
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            posts = []
            
            # Get posts based on sort method
            if sort_by == 'hot':
                submissions = subreddit.hot(limit=limit)
            elif sort_by == 'new':
                submissions = subreddit.new(limit=limit)
            elif sort_by == 'top':
                submissions = subreddit.top(time_filter=time_filter, limit=limit)
            elif sort_by == 'rising':
                submissions = subreddit.rising(limit=limit)
            else:
                submissions = subreddit.hot(limit=limit)
            
            for submission in submissions:
                post_data = self._parse_submission(submission, subreddit_name)
                posts.append(post_data)
            
            return posts
            
        except Exception as e:
            print(f"   Error fetching from r/{subreddit_name}: {str(e)[:50]}")
            return []
    
    def fetch_multiple_subreddits(
        self,
        subreddit_names: List[str],
        limit_per_sub: int = 25,
        time_filter: str = 'day',
        sort_by: str = 'hot'
    ) -> List[Dict]:
        """
        Fetch posts from multiple subreddits.
        
        Args:
            subreddit_names: List of subreddit names
            limit_per_sub: Posts to fetch per subreddit
            time_filter: Time filter for posts
            sort_by: Sort method
        
        Returns:
            Combined list of posts from all subreddits
        """
        all_posts = []
        
        for subreddit in subreddit_names:
            print(f"   Fetching from r/{subreddit}...")
            posts = self.fetch_subreddit_posts(
                subreddit,
                limit=limit_per_sub,
                time_filter=time_filter,
                sort_by=sort_by
            )
            all_posts.extend(posts)
            time.sleep(1)  # Rate limiting
        
        return all_posts
    
    def search_posts(
        self,
        query: str,
        subreddit_names: Optional[List[str]] = None,
        limit: int = 100,
        time_filter: str = 'week'
    ) -> List[Dict]:
        """
        Search for posts matching a query.
        
        Args:
            query: Search query string
            subreddit_names: List of subreddits to search (None = all financial subs)
            limit: Maximum number of results
            time_filter: Time filter for search
        
        Returns:
            List of matching posts
        """
        if subreddit_names is None:
            subreddit_names = self.FINANCIAL_SUBREDDITS
        
        all_posts = []
        
        for subreddit_name in subreddit_names:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                submissions = subreddit.search(
                    query,
                    time_filter=time_filter,
                    limit=limit // len(subreddit_names)
                )
                
                for submission in submissions:
                    post_data = self._parse_submission(submission, subreddit_name)
                    all_posts.append(post_data)
                
                time.sleep(1)
                
            except Exception as e:
                print(f"   Error searching r/{subreddit_name}: {str(e)[:50]}")
                continue
        
        return all_posts
    
    def get_post_with_comments(
        self,
        post_id: str,
        comment_limit: int = 50
    ) -> Dict:
        """
        Get a post with its top comments.
        
        Args:
            post_id: Reddit post ID
            comment_limit: Maximum number of comments to fetch
        
        Returns:
            Dictionary with post data and comments
        """
        try:
            submission = self.reddit.submission(id=post_id)
            submission.comments.replace_more(limit=0)  # Remove "load more" comments
            
            post_data = self._parse_submission(submission, submission.subreddit.display_name)
            
            comments = []
            for comment in submission.comments.list()[:comment_limit]:
                if hasattr(comment, 'body'):
                    comments.append({
                        'author': str(comment.author) if comment.author else '[deleted]',
                        'body': comment.body,
                        'score': comment.score,
                        'created_utc': datetime.fromtimestamp(comment.created_utc, tz=timezone.utc).isoformat(),
                    })
            
            post_data['comments'] = comments
            post_data['comment_count'] = len(comments)
            
            return post_data
            
        except Exception as e:
            print(f"   Error fetching post {post_id}: {str(e)[:50]}")
            return {}
    
    def _parse_submission(self, submission, subreddit_name: str) -> Dict:
        """
        Parse a Reddit submission into a dictionary.
        
        Args:
            submission: PRAW submission object
            subreddit_name: Name of the subreddit
        
        Returns:
            Dictionary with post data
        """
        return {
            'id': submission.id,
            'title': submission.title,
            'subreddit': subreddit_name,
            'author': str(submission.author) if submission.author else '[deleted]',
            'score': submission.score,
            'upvote_ratio': submission.upvote_ratio,
            'num_comments': submission.num_comments,
            'created_utc': datetime.fromtimestamp(submission.created_utc, tz=timezone.utc).isoformat(),
            'url': f"https://reddit.com{submission.permalink}",
            'selftext': submission.selftext,
            'is_self': submission.is_self,
            'link_flair_text': submission.link_flair_text,
            'distinguished': submission.distinguished,
            'stickied': submission.stickied,
            'over_18': submission.over_18,
        }
    
    def get_trending_tickers(
        self,
        subreddit_names: Optional[List[str]] = None,
        limit: int = 100
    ) -> Dict[str, int]:
        """
        Extract trending stock tickers from subreddit posts.
        
        Args:
            subreddit_names: Subreddits to analyze
            limit: Number of posts to analyze per subreddit
        
        Returns:
            Dictionary of ticker symbols and their mention counts
        """
        import re
        
        if subreddit_names is None:
            subreddit_names = ['wallstreetbets', 'stocks', 'investing']
        
        ticker_pattern = re.compile(r'\$?[A-Z]{1,5}(?=\s|$|\.|,|!|\?)')
        ticker_counts = {}
        
        posts = self.fetch_multiple_subreddits(
            subreddit_names,
            limit_per_sub=limit,
            time_filter='day',
            sort_by='hot'
        )
        
        for post in posts:
            # Search in title
            tickers = ticker_pattern.findall(post['title'])
            for ticker in tickers:
                ticker = ticker.strip('$')
                # Filter out common words
                if ticker not in ['USA', 'CEO', 'IPO', 'ETF', 'API', 'SEC']:
                    ticker_counts[ticker] = ticker_counts.get(ticker, 0) + 1
            
            # Search in body text
            if post['selftext']:
                tickers = ticker_pattern.findall(post['selftext'])
                for ticker in tickers:
                    ticker = ticker.strip('$')
                    if ticker not in ['USA', 'CEO', 'IPO', 'ETF', 'API', 'SEC']:
                        ticker_counts[ticker] = ticker_counts.get(ticker, 0) + 1
        
        # Sort by count
        return dict(sorted(ticker_counts.items(), key=lambda x: x[1], reverse=True))


class RedditDataAggregator:
    """Aggregate and analyze Reddit data for financial insights."""
    
    @staticmethod
    def calculate_sentiment_score(posts: List[Dict]) -> Dict:
        """
        Calculate basic sentiment metrics from posts.
        
        Args:
            posts: List of Reddit posts
        
        Returns:
            Dictionary with sentiment metrics
        """
        if not posts:
            return {}
        
        total_score = sum(p['score'] for p in posts)
        avg_score = total_score / len(posts)
        avg_upvote_ratio = sum(p['upvote_ratio'] for p in posts) / len(posts)
        total_comments = sum(p['num_comments'] for p in posts)
        
        return {
            'total_posts': len(posts),
            'total_score': total_score,
            'average_score': round(avg_score, 2),
            'average_upvote_ratio': round(avg_upvote_ratio, 3),
            'total_comments': total_comments,
            'average_comments': round(total_comments / len(posts), 2),
        }
    
    @staticmethod
    def get_top_posts_by_engagement(posts: List[Dict], limit: int = 10) -> List[Dict]:
        """
        Get top posts by engagement (score + comments).
        
        Args:
            posts: List of Reddit posts
            limit: Number of top posts to return
        
        Returns:
            List of top posts sorted by engagement
        """
        # Calculate engagement score
        for post in posts:
            post['engagement_score'] = post['score'] + (post['num_comments'] * 2)
        
        # Sort by engagement
        sorted_posts = sorted(posts, key=lambda x: x['engagement_score'], reverse=True)
        
        return sorted_posts[:limit]
    
    @staticmethod
    def filter_by_keywords(posts: List[Dict], keywords: List[str]) -> List[Dict]:
        """
        Filter posts by keywords in title or body.
        
        Args:
            posts: List of posts
            keywords: List of keywords to search for
        
        Returns:
            Filtered list of posts
        """
        filtered = []
        keywords_lower = [k.lower() for k in keywords]
        
        for post in posts:
            text = (post['title'] + ' ' + post.get('selftext', '')).lower()
            if any(keyword in text for keyword in keywords_lower):
                filtered.append(post)
        
        return filtered

