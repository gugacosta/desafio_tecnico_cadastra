-- Schema for PostgreSQL

-- Generic application logs (API, DB connection, processing, etc.)
CREATE TABLE IF NOT EXISTS logs (
  id BIGSERIAL PRIMARY KEY,
  log_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  log_type TEXT NOT NULL,        -- e.g., api, db, process, error
  message TEXT NOT NULL,
  details JSONB                  -- optional structured metadata
);

CREATE INDEX IF NOT EXISTS idx_logs_type_time ON logs (log_type, log_time DESC);

-- Bitcoin history (BTC) - Updated to match CoinCap API v3 schema
CREATE TABLE IF NOT EXISTS bitcoin_history (
  id BIGSERIAL PRIMARY KEY,
  timestamp BIGINT NOT NULL,                    -- Unix timestamp when the data was retrieved
  asset_id TEXT NOT NULL,                       -- The ID or slug of the asset (e.g., "bitcoin")
  rank TEXT,                                    -- The rank of the asset
  symbol TEXT,                                  -- The symbol of the asset (e.g., "BTC")
  name TEXT,                                    -- The full name of the asset (e.g., "Bitcoin")
  supply NUMERIC(40,18),                       -- Total supply of the asset
  max_supply NUMERIC(40,18),                   -- The max supply of the asset, or 0 if unlimited
  market_cap_usd NUMERIC(40,18),               -- The market capitalization in USD
  volume_usd_24hr NUMERIC(40,18),              -- The 24-hour volume in USD
  price_usd NUMERIC(40,18),                    -- The current price in USD
  change_percent_24hr NUMERIC(20,18),          -- The percentage change in price in the last 24 hours
  vwap_24hr NUMERIC(40,18),                    -- Volume Weighted Average Price (VWAP) over the last 24 hours
  explorer TEXT,                                -- URL to a block explorer for the asset
  tokens JSONB,                                 -- Mapping of chain IDs to token address arrays
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(timestamp, asset_id)
);

CREATE INDEX IF NOT EXISTS idx_bitcoin_timestamp ON bitcoin_history (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_bitcoin_asset_id ON bitcoin_history (asset_id);
CREATE INDEX IF NOT EXISTS idx_bitcoin_price_usd ON bitcoin_history (price_usd);
CREATE INDEX IF NOT EXISTS idx_bitcoin_market_cap ON bitcoin_history (market_cap_usd);

-- Ethereum history (ETH) - Updated to match CoinCap API v3 schema
CREATE TABLE IF NOT EXISTS ethereum_history (
  id BIGSERIAL PRIMARY KEY,
  timestamp BIGINT NOT NULL,                    -- Unix timestamp when the data was retrieved
  asset_id TEXT NOT NULL,                       -- The ID or slug of the asset (e.g., "ethereum")
  rank TEXT,                                    -- The rank of the asset
  symbol TEXT,                                  -- The symbol of the asset (e.g., "ETH")
  name TEXT,                                    -- The full name of the asset (e.g., "Ethereum")
  supply NUMERIC(40,18),                       -- Total supply of the asset
  max_supply NUMERIC(40,18),                   -- The max supply of the asset, or 0 if unlimited
  market_cap_usd NUMERIC(40,18),               -- The market capitalization in USD
  volume_usd_24hr NUMERIC(40,18),              -- The 24-hour volume in USD
  price_usd NUMERIC(40,18),                    -- The current price in USD
  change_percent_24hr NUMERIC(20,18),          -- The percentage change in price in the last 24 hours
  vwap_24hr NUMERIC(40,18),                    -- Volume Weighted Average Price (VWAP) over the last 24 hours
  explorer TEXT,                                -- URL to a block explorer for the asset
  tokens JSONB,                                 -- Mapping of chain IDs to token address arrays
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(timestamp, asset_id)
);

CREATE INDEX IF NOT EXISTS idx_ethereum_timestamp ON ethereum_history (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_ethereum_asset_id ON ethereum_history (asset_id);
CREATE INDEX IF NOT EXISTS idx_ethereum_price_usd ON ethereum_history (price_usd);
CREATE INDEX IF NOT EXISTS idx_ethereum_market_cap ON ethereum_history (market_cap_usd);

