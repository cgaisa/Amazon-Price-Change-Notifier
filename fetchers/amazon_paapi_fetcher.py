"""Amazon Product Advertising API (PAAPI) implementation."""
import re
from typing import Dict, Optional
from paapi5_python_sdk.api.default_api import DefaultApi
from paapi5_python_sdk.models.get_items_request import GetItemsRequest
from paapi5_python_sdk.models.get_items_resource import GetItemsResource
from paapi5_python_sdk.models.partner_type import PartnerType
from paapi5_python_sdk.rest import ApiException
from paapi5_python_sdk.configuration import Configuration
from paapi5_python_sdk.auth.credentials import Credentials
from interfaces import PriceFetcher
from config import Config


class AmazonPAAPIFetcher(PriceFetcher):
    """Fetches product data using Amazon Product Advertising API 5.0."""
    
    def __init__(self):
        self.access_key = Config.AMAZON_ACCESS_KEY
        self.secret_key = Config.AMAZON_SECRET_KEY
        self.associate_tag = Config.AMAZON_ASSOCIATE_TAG
        self.region = Config.AMAZON_REGION
        
        credentials = Credentials(
            access_key=self.access_key,
            secret_key=self.secret_key
        )
        
        configuration = Configuration(
            credentials=credentials,
            host=f"webservices.amazon.{self._get_region_domain()}",
            region=self.region
        )
        
        self.api = DefaultApi(configuration=configuration)
    
    def _get_region_domain(self) -> str:
        """Map region to domain suffix."""
        region_map = {
            "us-east-1": "com",
            "us-west-1": "com",
            "eu-west-1": "co.uk",
            "eu-central-1": "de",
            "ap-southeast-1": "com.au",
            "ap-northeast-1": "co.jp"
        }
        return region_map.get(self.region, "com")
    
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
        """Fetch product data from Amazon PAAPI."""
        asin = self._extract_asin_from_url(product_url)
        if not asin:
            return None
        
        try:
            get_items_resource = [
                GetItemsResource.ITEM_INFO_TITLE,
                GetItemsResource.OFFERS_LISTINGS_PRICE,
                GetItemsResource.IMAGES_PRIMARY_LARGE,
                GetItemsResource.ITEM_INFO_BY_LINE_INFO,
            ]
            
            request = GetItemsRequest(
                partner_tag=self.associate_tag,
                partner_type=PartnerType.ASSOCIATES,
                item_ids=[asin],
                resources=get_items_resource,
                marketplace="www.amazon.com"
            )
            
            response = self.api.get_items(request)
            
            if response.items_result and response.items_result.items:
                item = response.items_result.items[0]
                
                title = None
                if item.item_info and item.item_info.title:
                    title = item.item_info.title.display_value
                
                price = None
                currency = "USD"
                if item.offers and item.offers.listings:
                    listing = item.offers.listings[0]
                    if listing.price:
                        price = float(listing.price.display_amount.replace("$", "").replace(",", ""))
                        currency = listing.price.currency or "USD"
                
                image_url = None
                if item.images and item.images.primary:
                    if item.images.primary.large:
                        image_url = item.images.primary.large.url
                
                if price is None:
                    return None
                
                return {
                    "price": price,
                    "title": title or "Unknown Product",
                    "image_url": image_url,
                    "asin": asin,
                    "currency": currency
                }
            
            return None
            
        except ApiException as e:
            if Config.APP_DEBUG:
                print(f"PAAPI Error: {e}")
            return None
        except Exception as e:
            if Config.APP_DEBUG:
                print(f"Unexpected error in PAAPI fetch: {e}")
            return None


