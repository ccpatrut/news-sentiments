"""Main entry point for the news scraper application.

This is a clean entry point that simply bootstraps and runs the application.
Follows SOLID principles with proper separation of concerns.
"""

from .config import AppConfig
from .app import NewsScraperApp
from .display import NewsDisplay


def main():
    """Main entry point for the application."""
    try:
        # Load configuration
        config = AppConfig.from_env()
        config.validate()
        
        # Create and run application
        app = NewsScraperApp(config)
        app.run()
        
    except ValueError as e:
        # Configuration errors
        NewsDisplay.print_config_missing_error()
        print(f"\nError details: {e}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        raise


if __name__ == "__main__":
    main()

