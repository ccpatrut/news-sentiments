# News Scraper Architecture

## SOLID Principles Implementation

This project strictly follows SOLID principles for maintainable, extensible code.

### Single Responsibility Principle (SRP)

Each module has ONE clear responsibility:

| Module | Responsibility |
|--------|---------------|
| `config.py` | Configuration loading and validation |
| `news_api_client.py` | News API HTTP communication |
| `web_scraper.py` | Web page content extraction |
| `direct_scrapers.py` | Direct website news scraping |
| `news_fetchers.py` | Category-specific news fetching strategies |
| `data_processor.py` | Data transformation and CSV export |
| `display.py` | Console output formatting |
| `app.py` | Application orchestration |
| `main.py` | Entry point and error handling |

### Open/Closed Principle (OCP)

The system is **open for extension** but **closed for modification**:

#### Adding a New News Category

```python
# Create new category without modifying existing code
class RealEstateNews(NewsCategory):
    def fetch(self, page_size: int = 50):
        # Implementation
        pass
```

#### Adding a New Direct Scraper

```python
# Extend without modifying existing scrapers
class BloombergScraper(DirectNewsScraper):
    def fetch_news(self, limit: int = 50):
        # Implementation
        pass
```

### Liskov Substitution Principle (LSP)

All implementations can be substituted for their base classes:

```python
# Any NewsCategory can be used interchangeably
categories: List[NewsCategory] = [
    FinancialNews(client),
    PoliticalNews(client),
    CustomNews(client),  # Any subclass works
]

# Any DirectNewsScraper can be used interchangeably
scrapers: List[DirectNewsScraper] = [
    InvestingComScraper(),
    MarketWatchScraper(),
    CustomScraper(),  # Any subclass works
]
```

### Interface Segregation Principle (ISP)

Classes don't depend on interfaces they don't use:

- `NewsAPIClient` - Only API communication methods
- `ArticleScraper` - Only web scraping methods
- `NewsDataProcessor` - Only data processing methods
- `NewsDisplay` - Only display methods

Each component has a focused interface.

### Dependency Inversion Principle (DIP)

High-level modules don't depend on low-level modules. Both depend on abstractions:

```python
# High-level orchestrator
class NewsScraperApp:
    def __init__(self, config: AppConfig):
        # Depends on abstractions, not concrete implementations
        self.api_client = NewsAPIClient(config.news_api_key)
        self.scraper = ArticleScraper(...)
        self.processor = NewsDataProcessor()
        
        # Categories depend on abstract NewsCategory
        self.categories: List[NewsCategory] = [...]
```

## Design Patterns

### 1. Strategy Pattern

`NewsCategory` is an abstract strategy for different fetching approaches:

```python
class NewsCategory(ABC):
    @abstractmethod
    def fetch(self, page_size: int) -> List[Dict]:
        pass
```

Concrete strategies:
- `FinancialNews`
- `PoliticalNews`
- `MacroeconomicNews`
- `TechnologyNews`
- etc.

### 2. Dependency Injection

Components receive dependencies via constructor:

```python
# Dependencies injected, not created internally
class NewsScraperApp:
    def __init__(self, config: AppConfig):
        self.api_client = NewsAPIClient(config.news_api_key)
        self.categories = [
            FinancialNews(self.api_client, self.scraper),  # Injected
            PoliticalNews(self.api_client, self.scraper),  # Injected
        ]
```

### 3. Composition over Inheritance

`NewsScraperApp` composes services instead of inheriting:

```python
class NewsScraperApp:
    def __init__(self, config):
        # Composed of multiple services
        self.api_client = NewsAPIClient(...)
        self.scraper = ArticleScraper(...)
        self.processor = NewsDataProcessor()
        self.display = NewsDisplay()
```

### 4. Factory Pattern (Implicit)

`AppConfig.from_env()` is a factory method:

```python
@classmethod
def from_env(cls) -> 'AppConfig':
    # Creates and returns configured instance
    return cls(...)
```

## Module Dependencies

```
main.py
  └── app.py
       ├── config.py
       ├── news_api_client.py
       ├── web_scraper.py
       ├── news_fetchers.py
       │    └── news_api_client.py
       │    └── web_scraper.py
       ├── direct_scrapers.py
       ├── data_processor.py
       └── display.py
```

**Key points:**
- No circular dependencies
- Clear hierarchy
- Each module can be tested independently

## Data Flow

```
1. main.py
   ↓
2. Load config from .env (config.py)
   ↓
3. Create app with dependencies (app.py)
   ↓
4. Fetch news from multiple sources
   ├── News API categories (news_fetchers.py → news_api_client.py)
   └── Direct scrapers (direct_scrapers.py)
   ↓
5. Optionally scrape full content (web_scraper.py)
   ↓
6. Transform to DataFrame (data_processor.py)
   ↓
7. Clean and deduplicate (data_processor.py)
   ↓
8. Display results (display.py)
   ↓
9. Save to CSV (data_processor.py)
```

## Extension Points

### Adding a New Feature

1. **New news category**: Extend `NewsCategory` in `news_fetchers.py`
2. **New data source**: Extend `DirectNewsScraper` in `direct_scrapers.py`
3. **New output format**: Add method to `NewsDataProcessor`
4. **New display style**: Add method to `NewsDisplay`

### Example: Adding JSON Export

```python
# In data_processor.py
def save_to_json(self, df: pd.DataFrame, filename_prefix: str) -> str:
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'{filename_prefix}_{timestamp}.json'
    df.to_json(filename, orient='records', indent=2)
    return filename

# In app.py
def run(self):
    # ... existing code ...
    csv_file = self.data_processor.save_to_csv(df)
    json_file = self.data_processor.save_to_json(df, 'news')
```

## Testing Strategy

Each module can be unit tested independently:

```python
# Test config loading
def test_config_from_env():
    config = AppConfig.from_env()
    assert config.news_api_key is not None

# Test API client (with mocks)
def test_news_api_client():
    client = NewsAPIClient('test_key')
    # Mock requests and test

# Test data processor
def test_data_processor():
    processor = NewsDataProcessor()
    articles = [...]
    df = processor.articles_to_dataframe(articles)
    assert len(df) == len(articles)
```

## Performance Considerations

1. **Rate Limiting**: Built-in delays between scrape requests
2. **Parallel Fetching**: Multiple categories fetched sequentially (can be parallelized)
3. **Caching**: Not implemented (could be added)
4. **Database**: Currently CSV (could be extended to PostgreSQL)

## Security Considerations

1. **API Keys**: Stored in `.env`, never committed to git
2. **User Agent**: Proper user agent string for scrapers
3. **Rate Limiting**: Respectful delays to avoid overwhelming servers
4. **Error Handling**: Graceful failure, no exposed credentials

## Future Enhancements

Potential additions that maintain SOLID principles:

1. **Database Support**: New `DatabaseStorage` class implementing storage interface
2. **Async Fetching**: Async versions of fetchers for parallel execution
3. **Caching Layer**: `CacheClient` wrapper around API client
4. **Notification System**: New `Notifier` component for alerts
5. **Sentiment Analysis**: New `SentimentAnalyzer` processor
6. **API Server**: REST API exposing scraper functionality

All can be added without modifying existing code! 🎉

