"""Scheduler for periodic price monitoring."""
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
from config import Config
from models import Database, Product
from services.price_comparator import PriceComparator
from services.alert_service import AlertServiceFactory
from fetchers import AmazonPAAPIFetcher, ThirdPartyAmazonFetcher


class PriceMonitorScheduler:
    """Manages scheduled price monitoring jobs."""
    
    def __init__(self):
        self.db = Database()
        self.db.init_db()
        self.comparator = PriceComparator(self.db)
        self.alert_service = AlertServiceFactory.create()
        self.fetcher = self._create_fetcher()
        self.scheduler = BlockingScheduler()
    
    def _create_fetcher(self):
        """Create appropriate price fetcher based on configuration."""
        provider = Config.AMAZON_API_PROVIDER.lower()
        
        if provider == "amazon_paapi":
            return AmazonPAAPIFetcher()
        elif provider == "third_party":
            return ThirdPartyAmazonFetcher()
        else:
            raise ValueError(f"Unknown Amazon API provider: {provider}")
    
    def check_prices(self):
        """Check prices for all products and send alerts if needed."""
        session = self.db.get_session()
        try:
            products = session.query(Product).all()
            
            if Config.APP_DEBUG:
                print(f"[{datetime.now()}] Checking prices for {len(products)} products...")
            
            for product in products:
                try:
                    product_data = self.fetcher.fetch_price(product.url)
                    
                    if not product_data:
                        if Config.APP_DEBUG:
                            print(f"Failed to fetch price for product {product.id}: {product.url}")
                        continue
                    
                    new_price = product_data["price"]
                    currency = product_data.get("currency", "USD")
                    
                    should_alert, old_price = self.comparator.should_alert(product.id, new_price)
                    
                    if should_alert:
                        percentage_drop = self.comparator.calculate_percentage_drop(old_price, new_price)
                        
                        alert_data = {
                            "title": product_data.get("title", product.title or "Product"),
                            "url": product.url,
                            "image_url": product_data.get("image_url", product.image_url),
                            "currency": currency
                        }
                        
                        success = self.alert_service.send_alert(
                            alert_data, old_price, new_price, percentage_drop
                        )
                        
                        if success:
                            self.comparator.record_alert(product.id, old_price, new_price, percentage_drop)
                            if Config.APP_DEBUG:
                                print(f"Alert sent for product {product.id}: {percentage_drop:.1f}% drop")
                        else:
                            if Config.APP_DEBUG:
                                print(f"Failed to send alert for product {product.id}")
                    
                    self.comparator.record_price(product.id, new_price, currency)
                    
                    if product.title != product_data.get("title"):
                        product.title = product_data.get("title")
                    if product.image_url != product_data.get("image_url"):
                        product.image_url = product_data.get("image_url")
                    if product.asin != product_data.get("asin"):
                        product.asin = product_data.get("asin")
                    
                    session.commit()
                    
                except Exception as e:
                    if Config.APP_DEBUG:
                        print(f"Error processing product {product.id}: {e}")
                    session.rollback()
                    continue
            
            if Config.APP_DEBUG:
                print(f"[{datetime.now()}] Price check completed")
                
        finally:
            session.close()
    
    def start(self):
        """Start the scheduler."""
        interval_hours = Config.PRICE_CHECK_INTERVAL_HOURS
        
        self.scheduler.add_job(
            self.check_prices,
            trigger=IntervalTrigger(hours=interval_hours),
            id="price_check_job",
            name="Price Check Job",
            replace_existing=True
        )
        
        if Config.APP_DEBUG:
            print(f"Scheduler started. Checking prices every {interval_hours} hours.")
            print(f"Next check will run at: {self.scheduler.get_jobs()[0].next_run_time}")
        
        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            if Config.APP_DEBUG:
                print("Scheduler stopped")
    
    def run_once(self):
        """Run price check once (for testing)."""
        self.check_prices()


