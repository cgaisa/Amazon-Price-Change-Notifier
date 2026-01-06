# Amazon Price Change Notifier

A production-ready backend system for monitoring Amazon product prices and sending WhatsApp alerts when prices drop below a configured threshold.

## Features

- 🔄 Automatic price monitoring every 6 hours (configurable)
- 📊 Price drop detection with configurable threshold
- 📱 WhatsApp alerts via Meta Business API or Twilio
- 🏗️ Clean architecture with interchangeable components
- 💾 Persistent storage of price history and alert tracking
- 🔌 Support for Amazon PAAPI and third-party APIs
- 🚫 Duplicate alert prevention

## Architecture

The system is built with clear separation of concerns:

- **Interfaces**: Abstract base classes for price fetching and alerting
- **Fetchers**: Amazon PAAPI and third-party API implementations
- **Services**: Price comparison logic and WhatsApp alert services
- **Models**: Database models for products, price history, and alerts
- **Scheduler**: Automated job runner using APScheduler

## Prerequisites

- Python 3.8 or higher
- Amazon Product Advertising API credentials (or third-party API)
- WhatsApp Business API access (Meta or Twilio)

## Setup

### 1. Clone and Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy the example environment file and configure it:

```bash
# On Windows
copy env.example .env

# On Linux/Mac
cp env.example .env
```

Edit `.env` and fill in all required values:

#### Amazon API Configuration

**Option 1: Amazon PAAPI (Official)**
```
AMAZON_API_PROVIDER=amazon_paapi
AMAZON_ACCESS_KEY=your_access_key
AMAZON_SECRET_KEY=your_secret_key
AMAZON_ASSOCIATE_TAG=your_associate_tag
AMAZON_REGION=us-east-1
```

**Option 2: Third-Party API**
```
AMAZON_API_PROVIDER=third_party
AMAZON_THIRD_PARTY_API_KEY=your_api_key
AMAZON_THIRD_PARTY_ENDPOINT=https://api.example.com
```

#### WhatsApp Configuration

**Option 1: Meta WhatsApp Business API**
```
WHATSAPP_PROVIDER=meta
WHATSAPP_ACCESS_TOKEN=your_access_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
WHATSAPP_BUSINESS_ACCOUNT_ID=your_business_account_id
WHATSAPP_TEMPLATE_NAME=price_drop_alert
WHATSAPP_TO_NUMBER=+1234567890
```

**Option 2: Twilio WhatsApp**
```
WHATSAPP_PROVIDER=twilio
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
WHATSAPP_TO_NUMBER=+1234567890
```

#### System Configuration

```
DATABASE_URL=sqlite:///price_monitor.db
PRICE_CHECK_INTERVAL_HOURS=6
PRICE_DROP_THRESHOLD_PERCENT=10
APP_ENV=production
APP_DEBUG=false
```

### 3. Initialize Database

The database will be automatically created on first run. To manually initialize:

```python
from models import Database
db = Database()
db.init_db()
```

### 4. Add Products to Monitor

Add products to the database using Python:

```python
from models import Database, Product

db = Database()
db.init_db()
session = db.get_session()

product = Product(
    url="https://www.amazon.com/dp/B08N5WRWNW"
)
session.add(product)
session.commit()
session.close()
```

Or use SQL directly:

```sql
INSERT INTO products (url) VALUES ('https://www.amazon.com/dp/B08N5WRWNW');
```

## Usage

### Run Continuously (Scheduled)

```bash
python main.py
```

This will start the scheduler and run price checks every configured interval.

### Run Once (Testing)

```bash
python main.py --run-once
```

This runs a single price check and exits, useful for testing.

## WhatsApp Template Setup (Meta)

If using Meta WhatsApp Business API, you need to create a message template. The template should include these placeholders:

1. Product title
2. Old price
3. New price
4. Percentage drop
5. Product URL

Example template structure:
```
Price Drop Alert!

{{1}} - {{2}} → {{3}} ({{4}} off)
{{5}}
```

The header can include an image component for the product image.

## Project Structure

```
.
├── main.py                 # Application entry point
├── config.py              # Configuration management
├── models.py              # Database models
├── interfaces.py          # Abstract interfaces
├── scheduler.py           # Job scheduler
├── requirements.txt       # Python dependencies
├── env.example           # Environment template
├── README.md             # This file
├── fetchers/             # Price fetcher implementations
│   ├── __init__.py
│   ├── amazon_paapi_fetcher.py
│   └── third_party_fetcher.py
└── services/             # Business logic services
    ├── __init__.py
    ├── price_comparator.py
    └── alert_service.py
```

## Configuration Reference

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `AMAZON_API_PROVIDER` | `amazon_paapi` or `third_party` | Yes | `amazon_paapi` |
| `AMAZON_ACCESS_KEY` | PAAPI access key | If PAAPI | - |
| `AMAZON_SECRET_KEY` | PAAPI secret key | If PAAPI | - |
| `AMAZON_ASSOCIATE_TAG` | Amazon Associate tag | If PAAPI | - |
| `AMAZON_REGION` | AWS region | If PAAPI | `us-east-1` |
| `AMAZON_THIRD_PARTY_API_KEY` | Third-party API key | If third_party | - |
| `AMAZON_THIRD_PARTY_ENDPOINT` | Third-party API endpoint | If third_party | - |
| `WHATSAPP_PROVIDER` | `meta` or `twilio` | Yes | `meta` |
| `WHATSAPP_ACCESS_TOKEN` | Meta access token | If Meta | - |
| `WHATSAPP_PHONE_NUMBER_ID` | Meta phone number ID | If Meta | - |
| `WHATSAPP_BUSINESS_ACCOUNT_ID` | Meta business account ID | If Meta | - |
| `WHATSAPP_TEMPLATE_NAME` | Message template name | If Meta | `price_drop_alert` |
| `TWILIO_ACCOUNT_SID` | Twilio account SID | If Twilio | - |
| `TWILIO_AUTH_TOKEN` | Twilio auth token | If Twilio | - |
| `TWILIO_WHATSAPP_FROM` | Twilio WhatsApp number | If Twilio | - |
| `WHATSAPP_TO_NUMBER` | Recipient phone number | Yes | - |
| `DATABASE_URL` | Database connection string | No | `sqlite:///price_monitor.db` |
| `PRICE_CHECK_INTERVAL_HOURS` | Hours between checks | No | `6` |
| `PRICE_DROP_THRESHOLD_PERCENT` | Minimum drop to alert | No | `10` |
| `APP_ENV` | Environment name | No | `development` |
| `APP_DEBUG` | Enable debug logging | No | `true` |

## Database Schema

### Products
- `id`: Primary key
- `url`: Product URL (unique)
- `asin`: Amazon ASIN
- `title`: Product title
- `image_url`: Product image URL
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

### PriceHistory
- `id`: Primary key
- `product_id`: Foreign key to products
- `price`: Price value
- `currency`: Currency code
- `recorded_at`: Timestamp

### AlertHistory
- `id`: Primary key
- `product_id`: Foreign key to products
- `old_price`: Previous price
- `new_price`: Alerted price
- `percentage_drop`: Calculated drop percentage
- `sent_at`: Alert timestamp
- `alert_hash`: Unique hash to prevent duplicates

## Extending the System

### Adding a New Price Fetcher

1. Create a new class in `fetchers/` implementing `PriceFetcher`
2. Implement the `fetch_price()` method
3. Update the factory in `scheduler.py` to support your provider

### Adding a New Alert Service

1. Create a new class in `services/` implementing `AlertService`
2. Implement the `send_alert()` method
3. Update `AlertServiceFactory` to support your provider

## Troubleshooting

### Price Fetching Fails

- Verify API credentials are correct
- Check network connectivity
- Ensure product URLs are valid Amazon URLs
- Review debug logs with `APP_DEBUG=true`

### WhatsApp Alerts Not Sending

- Verify WhatsApp provider credentials
- Check template name matches your Meta template (if using Meta)
- Ensure recipient number is in correct format (E.164)
- Review API response errors in debug mode

### Database Issues

- Ensure write permissions for database file location
- Check `DATABASE_URL` format is correct
- Verify SQLAlchemy compatibility with your database

## License

This project is provided as-is for educational and production use.

## Contributing

When extending this system:
- Maintain the interface contracts
- Add configuration options to `.env.example`
- Update this README with new features
- Follow the existing code structure and patterns


