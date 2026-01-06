"""Price comparison and drop calculation logic."""
from typing import Optional, Tuple
from models import Database, PriceHistory, AlertHistory
from config import Config


class PriceComparator:
    """Handles price comparison and drop detection."""
    
    def __init__(self, db: Database):
        self.db = db
        self.threshold = Config.PRICE_DROP_THRESHOLD_PERCENT
    
    def calculate_percentage_drop(self, old_price: float, new_price: float) -> float:
        """Calculate percentage drop from old price to new price."""
        if old_price <= 0:
            return 0.0
        
        drop = ((old_price - new_price) / old_price) * 100
        return round(drop, 2)
    
    def should_alert(self, product_id: int, new_price: float) -> Tuple[bool, Optional[float]]:
        """
        Determine if an alert should be sent for a price drop.
        
        Args:
            product_id: ID of the product
            new_price: Current price
            
        Returns:
            Tuple of (should_alert: bool, old_price: Optional[float])
        """
        session = self.db.get_session()
        try:
            last_price_record = session.query(PriceHistory).filter(
                PriceHistory.product_id == product_id
            ).order_by(PriceHistory.recorded_at.desc()).first()
            
            if not last_price_record:
                return False, None
            
            old_price = last_price_record.price
            
            if new_price >= old_price:
                return False, None
            
            percentage_drop = self.calculate_percentage_drop(old_price, new_price)
            
            if percentage_drop < self.threshold:
                return False, None
            
            alert_hash = self._generate_alert_hash(product_id, old_price, new_price)
            
            existing_alert = session.query(AlertHistory).filter(
                AlertHistory.alert_hash == alert_hash
            ).first()
            
            if existing_alert:
                return False, None
            
            return True, old_price
            
        finally:
            session.close()
    
    def _generate_alert_hash(self, product_id: int, old_price: float, new_price: float) -> str:
        """Generate a unique hash for an alert to prevent duplicates."""
        import hashlib
        hash_string = f"{product_id}_{old_price}_{new_price}"
        return hashlib.md5(hash_string.encode()).hexdigest()
    
    def record_price(self, product_id: int, price: float, currency: str = "USD") -> None:
        """Record a new price in the database."""
        session = self.db.get_session()
        try:
            price_record = PriceHistory(
                product_id=product_id,
                price=price,
                currency=currency
            )
            session.add(price_record)
            session.commit()
        finally:
            session.close()
    
    def record_alert(self, product_id: int, old_price: float, new_price: float, 
                     percentage_drop: float) -> None:
        """Record that an alert was sent."""
        session = self.db.get_session()
        try:
            alert_hash = self._generate_alert_hash(product_id, old_price, new_price)
            alert_record = AlertHistory(
                product_id=product_id,
                old_price=old_price,
                new_price=new_price,
                percentage_drop=percentage_drop,
                alert_hash=alert_hash
            )
            session.add(alert_record)
            session.commit()
        finally:
            session.close()


