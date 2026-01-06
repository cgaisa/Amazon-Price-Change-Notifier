"""Third-party Amazon API fetcher implementation."""
import re
from typing import Dict, Optional
import requests
from interfaces import PriceFetcher
from config import Config


class ThirdPartyAmazonFetcher(PriceFetcher):
    """Fetches product data using a third-party Amazon API service."""
    
    def __init__(self):
        self.api_key = Config.AMAZON_THIRD_PARTY_API_KEY
        self.endpoint = Config.AMAZON_THIRD_PARTY_ENDPOINT.rstrip('/')
    
    def _extract_asin_from_url(self, url: str) -> Optional[str]:
        """Extract ASIN from Amazon product URL."""
        patterns = [
            r'/dp/([A-Z0-9]{10})',
            r'/product/([A-Z0-9]{10})',
            r'/gp/product/([A-Z0-9]{10})',
            r'asin=([A-Z0-9]{10})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                return match.group(1).upper()
        
        return None
    
    def fetch_price(self, product_url: str) -> Optional[Dict]:
        """Fetch product data from third-party API."""
        asin = self._extract_asin_from_url(product_url)
        if not asin:
            return None
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            params = {"asin": asin}
            
            response = requests.get(
                f"{self.endpoint}/product",
                headers=headers,
                params=params,
                timeout=10
            )
            
            response.raise_for_status()
            data = response.json()
            
            if not data.get("price"):
                return None
            
            return {
                "price": float(data.get("price", 0)),
                "title": data.get("title", "Unknown Product"),
                "image_url": data.get("image_url"),
                "asin": asin,
                "currency": data.get("currency", "USD")
            }
            
        except requests.exceptions.RequestException as e:
            if Config.APP_DEBUG:
                print(f"Third-party API Error: {e}")
            return None
        except (ValueError, KeyError) as e:
            if Config.APP_DEBUG:
                print(f"Error parsing third-party API response: {e}")
            return None


