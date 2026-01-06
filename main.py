"""Main entry point for the price monitoring system."""
import sys
from config import Config
from scheduler import PriceMonitorScheduler


def main():
    """Main application entry point."""
    try:
        Config.validate()
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please check your .env file and ensure all required values are set.")
        sys.exit(1)
    
    scheduler = PriceMonitorScheduler()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--run-once":
        print("Running price check once...")
        scheduler.run_once()
    else:
        scheduler.start()


if __name__ == "__main__":
    main()


