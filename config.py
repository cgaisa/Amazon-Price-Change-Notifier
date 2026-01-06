"""Configuration management for the price monitoring system."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""
    
    # Amazon API Configuration
    AMAZON_API_PROVIDER = os.getenv("AMAZON_API_PROVIDER", "amazon_paapi")
    AMAZON_ACCESS_KEY = os.getenv("AMAZON_ACCESS_KEY", "")
    AMAZON_SECRET_KEY = os.getenv("AMAZON_SECRET_KEY", "")
    AMAZON_ASSOCIATE_TAG = os.getenv("AMAZON_ASSOCIATE_TAG", "")
    AMAZON_REGION = os.getenv("AMAZON_REGION", "us-east-1")
    
    # Third-party Amazon API
    AMAZON_THIRD_PARTY_API_KEY = os.getenv("AMAZON_THIRD_PARTY_API_KEY", "")
    AMAZON_THIRD_PARTY_ENDPOINT = os.getenv("AMAZON_THIRD_PARTY_ENDPOINT", "")
    
    # WhatsApp Configuration
    WHATSAPP_PROVIDER = os.getenv("WHATSAPP_PROVIDER", "meta")
    WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
    WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
    WHATSAPP_BUSINESS_ACCOUNT_ID = os.getenv("WHATSAPP_BUSINESS_ACCOUNT_ID", "")
    WHATSAPP_TEMPLATE_NAME = os.getenv("WHATSAPP_TEMPLATE_NAME", "price_drop_alert")
    WHATSAPP_TO_NUMBER = os.getenv("WHATSAPP_TO_NUMBER", "")
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM", "")
    
    # Database Configuration
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///price_monitor.db")
    
    # Scheduler Configuration
    PRICE_CHECK_INTERVAL_HOURS = int(os.getenv("PRICE_CHECK_INTERVAL_HOURS", "6"))
    PRICE_DROP_THRESHOLD_PERCENT = float(os.getenv("PRICE_DROP_THRESHOLD_PERCENT", "10"))
    
    # General Settings
    APP_ENV = os.getenv("APP_ENV", "development")
    APP_DEBUG = os.getenv("APP_DEBUG", "true").lower() == "true"
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        errors = []
        
        if cls.AMAZON_API_PROVIDER == "amazon_paapi":
            if not cls.AMAZON_ACCESS_KEY:
                errors.append("AMAZON_ACCESS_KEY is required")
            if not cls.AMAZON_SECRET_KEY:
                errors.append("AMAZON_SECRET_KEY is required")
            if not cls.AMAZON_ASSOCIATE_TAG:
                errors.append("AMAZON_ASSOCIATE_TAG is required")
        elif cls.AMAZON_API_PROVIDER == "third_party":
            if not cls.AMAZON_THIRD_PARTY_API_KEY:
                errors.append("AMAZON_THIRD_PARTY_API_KEY is required")
            if not cls.AMAZON_THIRD_PARTY_ENDPOINT:
                errors.append("AMAZON_THIRD_PARTY_ENDPOINT is required")
        
        if cls.WHATSAPP_PROVIDER == "meta":
            if not cls.WHATSAPP_ACCESS_TOKEN:
                errors.append("WHATSAPP_ACCESS_TOKEN is required")
            if not cls.WHATSAPP_PHONE_NUMBER_ID:
                errors.append("WHATSAPP_PHONE_NUMBER_ID is required")
        elif cls.WHATSAPP_PROVIDER == "twilio":
            if not cls.TWILIO_ACCOUNT_SID:
                errors.append("TWILIO_ACCOUNT_SID is required")
            if not cls.TWILIO_AUTH_TOKEN:
                errors.append("TWILIO_AUTH_TOKEN is required")
        
        if not cls.WHATSAPP_TO_NUMBER:
            errors.append("WHATSAPP_TO_NUMBER is required")
        
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True


