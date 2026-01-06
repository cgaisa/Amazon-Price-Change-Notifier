"""Abstract interfaces for price fetching and alerting."""
from abc import ABC, abstractmethod
from typing import Dict, Optional


class PriceFetcher(ABC):
    """Abstract interface for fetching product prices from various sources."""
    
    @abstractmethod
    def fetch_price(self, product_url: str) -> Optional[Dict]:
        """
        Fetch product information including price, title, and image.
        
        Args:
            product_url: URL of the product to fetch
            
        Returns:
            Dictionary containing:
                - price: float
                - title: str
                - image_url: str
                - asin: str (optional)
                - currency: str (default: USD)
            Returns None if fetch fails
        """
        pass


class AlertService(ABC):
    """Abstract interface for sending alerts via various providers."""
    
    @abstractmethod
    def send_alert(self, product_data: Dict, old_price: float, new_price: float, 
                   percentage_drop: float) -> bool:
        """
        Send an alert about a price drop.
        
        Args:
            product_data: Dictionary with product information (title, url, image_url)
            old_price: Previous price
            new_price: Current price
            percentage_drop: Percentage drop calculated
            
        Returns:
            True if alert sent successfully, False otherwise
        """
        pass


