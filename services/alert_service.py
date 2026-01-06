"""Alert service implementations for WhatsApp."""
import requests
from typing import Dict
from abc import ABC
from interfaces import AlertService
from config import Config


class MetaWhatsAppService(AlertService):
    """WhatsApp alert service using Meta Business API."""
    
    def __init__(self):
        self.access_token = Config.WHATSAPP_ACCESS_TOKEN
        self.phone_number_id = Config.WHATSAPP_PHONE_NUMBER_ID
        self.template_name = Config.WHATSAPP_TEMPLATE_NAME
        self.to_number = Config.WHATSAPP_TO_NUMBER
        self.base_url = f"https://graph.facebook.com/v18.0/{self.phone_number_id}/messages"
    
    def send_alert(self, product_data: Dict, old_price: float, new_price: float,
                   percentage_drop: float) -> bool:
        """Send WhatsApp alert via Meta Business API."""
        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            product_title = product_data.get("title", "Product")
            product_url = product_data.get("url", "")
            image_url = product_data.get("image_url", "")
            currency = product_data.get("currency", "USD")
            
            currency_symbol = "$" if currency == "USD" else currency
            
            components = [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": product_title},
                        {"type": "text", "text": f"{currency_symbol}{old_price:.2f}"},
                        {"type": "text", "text": f"{currency_symbol}{new_price:.2f}"},
                        {"type": "text", "text": f"{percentage_drop:.1f}%"},
                        {"type": "text", "text": product_url}
                    ]
                }
            ]
            
            if image_url:
                components.insert(0, {
                    "type": "header",
                    "parameters": [
                        {
                            "type": "image",
                            "image": {
                                "link": image_url
                            }
                        }
                    ]
                })
            
            payload = {
                "messaging_product": "whatsapp",
                "to": self.to_number,
                "type": "template",
                "template": {
                    "name": self.template_name,
                    "language": {"code": "en"},
                    "components": components
                }
            }
            
            response = requests.post(self.base_url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            
            return True
            
        except requests.exceptions.RequestException as e:
            if Config.APP_DEBUG:
                print(f"Meta WhatsApp API Error: {e}")
            return False
        except Exception as e:
            if Config.APP_DEBUG:
                print(f"Unexpected error sending Meta WhatsApp alert: {e}")
            return False


class TwilioWhatsAppService(AlertService):
    """WhatsApp alert service using Twilio."""
    
    def __init__(self):
        self.account_sid = Config.TWILIO_ACCOUNT_SID
        self.auth_token = Config.TWILIO_AUTH_TOKEN
        self.from_number = Config.TWILIO_WHATSAPP_FROM
        self.to_number = Config.WHATSAPP_TO_NUMBER
        self.base_url = f"https://api.twilio.com/2010-04-01/Accounts/{self.account_sid}/Messages.json"
    
    def send_alert(self, product_data: Dict, old_price: float, new_price: float,
                   percentage_drop: float) -> bool:
        """Send WhatsApp alert via Twilio."""
        try:
            product_title = product_data.get("title", "Product")
            product_url = product_data.get("url", "")
            image_url = product_data.get("image_url", "")
            currency = product_data.get("currency", "USD")
            
            currency_symbol = "$" if currency == "USD" else currency
            
            message_body = (
                f"💰 Price Drop Alert!\n\n"
                f"📦 {product_title}\n\n"
                f"Old Price: {currency_symbol}{old_price:.2f}\n"
                f"New Price: {currency_symbol}{new_price:.2f}\n"
                f"Drop: {percentage_drop:.1f}%\n\n"
                f"🔗 {product_url}"
            )
            
            data = {
                "From": f"whatsapp:{self.from_number}",
                "To": f"whatsapp:{self.to_number}",
                "Body": message_body
            }
            
            if image_url:
                data["MediaUrl"] = image_url
            
            response = requests.post(
                self.base_url,
                data=data,
                auth=(self.account_sid, self.auth_token),
                timeout=10
            )
            response.raise_for_status()
            
            return True
            
        except requests.exceptions.RequestException as e:
            if Config.APP_DEBUG:
                print(f"Twilio WhatsApp API Error: {e}")
            return False
        except Exception as e:
            if Config.APP_DEBUG:
                print(f"Unexpected error sending Twilio WhatsApp alert: {e}")
            return False


class AlertServiceFactory:
    """Factory for creating alert service instances."""
    
    @staticmethod
    def create() -> AlertService:
        """Create an alert service based on configuration."""
        provider = Config.WHATSAPP_PROVIDER.lower()
        
        if provider == "meta":
            return MetaWhatsAppService()
        elif provider == "twilio":
            return TwilioWhatsAppService()
        else:
            raise ValueError(f"Unknown WhatsApp provider: {provider}")

