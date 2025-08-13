# Cryptocurrency Market ETL with CoinCap API

This application runs a comprehensive ETL (Extract, Transform, Load) pipeline that fetches cryptocurrency market data for Bitcoin and Ethereum from the CoinCap API v3 and loads it into PostgreSQL. The system includes comprehensive logging, error handling, and a modern database schema that matches the CoinCap API specification.

## Features

- **Modern ETL Pipeline**: Extract data from CoinCap API v3, transform to match database schema, load into PostgreSQL
- **Rich Data Schema**: Comprehensive cryptocurrency data including price, market cap, volume, supply, and more
- **Comprehensive Logging**: All operations logged to both console and database with structured metadata
- **Error Handling**: Robust error handling with detailed logging and graceful degradation
- **Database Integration**: PostgreSQL with optimized indexes and proper data types
- **Environment Configuration**: Flexible configuration through environment variables

## Requirements

- Python 3.10+
- PostgreSQL 12+
- CoinCap API access (optional token for higher rate limits)

## Project Structure

```
desafio_tecnico_cadastra/
├── app/                           # Application files
├── aux.py                        # Logging utility functions
├── db/
│   ├── __init__.py
│   ├── db_connection.py          # Database connection and utilities
│   └── schema.sql               # Database schema definition
├── extract/
│   └── coincap_data.py          # CoinCap API data extraction
├── load/
│   └── load_postgres.py         # PostgreSQL data loading
├── transform/
│   └── coincap_currency_transformation.py  # Data transformation
├── etl.py                       # Main ETL orchestration
├── requirements.txt              # Python dependencies
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

## Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd desafio_tecnico_cadastra
```

### 2. Create Virtual Environment

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows Command Prompt
.venv\Scripts\activate.bat

# Linux/macOS
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Copy the environment template and configure your settings:

```bash
# Copy the template
cp env_template.txt .env

# Edit .env with your actual values
```

#### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DB_USER` | PostgreSQL username | - | Yes |
| `DB_NAME` | PostgreSQL database name | - | Yes |
| `DB_HOST` | PostgreSQL host | localhost | Yes |
| `DB_PASSWORD` | PostgreSQL password | - | Yes |
| `DB_PORT` | PostgreSQL port | 5432 | Yes |
| `COINCAP_API_URL` | CoinCap API base URL | https://api.coincap.io | No |
| `COINCAP_TOKEN` | CoinCap API token (optional) | - | No |
| `MODE` | Application mode (running/initialize) | running | No |
| `LOG_LEVEL` | Logging level | INFO | No |

### 5. Database Setup

#### Option A: Using the ETL Application

```bash
# Set mode to initialize
export MODE=initialize

# Run the ETL application
python etl.py
```

#### Option B: Manual Database Setup

```bash
# Connect to PostgreSQL
psql -U your_user -d your_database

# Run the schema file
\i db/schema.sql
```

## Database Schema

The application uses a modern schema that matches the CoinCap API v3 specification:

### Tables

#### `bitcoin_history` and `ethereum_history`
- **timestamp**: Unix timestamp when data was retrieved
- **asset_id**: Asset slug (e.g., "bitcoin", "ethereum")
- **rank**: Asset ranking in the market
- **symbol**: Asset symbol (e.g., "BTC", "ETH")
- **name**: Full asset name
- **supply**: Total circulating supply
- **max_supply**: Maximum supply (0 if unlimited)
- **market_cap_usd**: Market capitalization in USD
- **volume_usd_24hr**: 24-hour trading volume
- **price_usd**: Current price in USD
- **change_percent_24hr**: 24-hour price change percentage
- **vwap_24hr**: Volume Weighted Average Price
- **explorer**: Block explorer URL
- **tokens**: JSONB field for chain ID to token address mapping
- **created_at**: Record creation timestamp

#### `logs`
- **id**: Unique log identifier
- **log_time**: Timestamp of the log entry
- **log_type**: Log category (api, db, process, error)
- **message**: Human-readable log message
- **details**: JSONB field for structured metadata

### Indexes

Optimized indexes for common query patterns:
- Timestamp-based queries
- Asset ID lookups
- Price and market cap analysis

## Usage

### Running the ETL Pipeline

```bash
# Normal operation
python etl.py

# Or with explicit mode
export MODE=running
python etl.py
```

### Initialize Database Only

```bash
export MODE=initialize
python etl.py
```

### Monitoring and Logs

The application provides comprehensive logging:

- **Console Output**: Real-time logging to console
- **Database Logs**: Persistent logging in the `logs` table
- **Structured Metadata**: JSONB fields for detailed operation information

#### Log Categories

- **`api`**: API calls and responses
- **`db`**: Database operations
- **`process`**: ETL process steps
- **`error`**: Error conditions and failures

## API Integration

### CoinCap API v3

The application integrates with CoinCap API v3 endpoints:

- **`/v3/assets/{slug}`**: Fetch individual asset data
- **Rate Limiting**: Respects API rate limits
- **Error Handling**: Graceful handling of API failures
- **Authentication**: Optional bearer token support

### Data Flow

1. **Extract**: Fetch data from CoinCap API
2. **Transform**: Map API response to database schema
3. **Load**: Insert transformed data into PostgreSQL
4. **Log**: Record all operations with metadata

## Error Handling

The application includes comprehensive error handling:

- **API Failures**: Graceful degradation when API is unavailable
- **Database Errors**: Detailed logging of database issues
- **Data Validation**: Validation of API responses before processing
- **Logging Failures**: Fallback to console logging if database logging fails

## Development

### Adding New Cryptocurrencies

1. Update the ETL script to fetch additional assets
2. Create corresponding database tables (use existing tables as templates)
3. Update transformation logic if needed

### Extending the Schema

1. Modify `db/schema.sql`
2. Update transformation functions
3. Add appropriate indexes for new fields

### Testing

```bash
# Run with test mode
export MODE=test
python etl.py
```

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Verify PostgreSQL is running
   - Check environment variables
   - Ensure database exists

2. **API Rate Limiting**
   - Add CoinCap API token to `.env`
   - Implement retry logic if needed

3. **Schema Mismatch**
   - Run `MODE=initialize` to recreate schema
   - Check API response format changes

### Log Analysis

Query the logs table for debugging:

```sql
-- Recent errors
SELECT * FROM logs WHERE log_type = 'error' ORDER BY log_time DESC LIMIT 10;

-- API operations
SELECT * FROM logs WHERE log_type = 'api' ORDER BY log_time DESC LIMIT 10;

-- Process flow
SELECT * FROM logs WHERE log_type = 'process' ORDER BY log_time DESC LIMIT 10;
```

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For issues and questions:
- Check the logs for error details
- Review the environment configuration
- Verify database connectivity
- Check CoinCap API status
