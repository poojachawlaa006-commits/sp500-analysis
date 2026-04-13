"""
S&P 500 Analysis — Script 1: Data Cleaning
===========================================
Author: [Your Name]
Description: Loads raw S&P 500 company and stock price data,
             cleans it, engineers new features, and saves
             cleaned versions ready for analysis.

Run this script first before running 02_eda_analysis.py
or 03_sql_analysis.py.

Usage:
    python notebooks/01_data_cleaning.py
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')


# ── Config ─────────────────────────────────────────────────────────────────
RAW_DIR   = "data/raw"
CLEAN_DIR = "data/clean"
os.makedirs(CLEAN_DIR, exist_ok=True)


# ── 1. Load raw data ────────────────────────────────────────────────────────
print("=" * 60)
print("S&P 500 DATA CLEANING")
print("=" * 60)

print("\n[1/6] Loading raw data...")
companies_raw = pd.read_csv(f"{RAW_DIR}/sp500_companies.csv")
stocks_raw    = pd.read_csv(f"{RAW_DIR}/sp500_stocks.csv")

print(f"  Companies: {companies_raw.shape[0]:,} rows, {companies_raw.shape[1]} columns")
print(f"  Stocks:    {stocks_raw.shape[0]:,} rows, {stocks_raw.shape[1]} columns")


# ── 2. Inspect raw data ─────────────────────────────────────────────────────
print("\n[2/6] Inspecting data quality...")
print("\n  Companies — missing values:")
print(companies_raw.isnull().sum().to_string())
print("\n  Stocks — missing values:")
print(stocks_raw.isnull().sum().to_string())
print(f"\n  Stocks date range: {stocks_raw['Date'].min()} to {stocks_raw['Date'].max()}")


# ── 3. Clean companies data ─────────────────────────────────────────────────
print("\n[3/6] Cleaning companies data...")
companies = companies_raw.copy()

# Standardise column names
companies.columns = companies.columns.str.lower().str.strip().str.replace(' ', '_')

# Drop rows missing critical fields
before = len(companies)
companies = companies.dropna(subset=['symbol', 'sector'])
print(f"  Dropped {before - len(companies)} rows missing symbol/sector")

# Convert market cap to numeric and create human-readable column
companies['marketcap'] = pd.to_numeric(companies['marketcap'], errors='coerce')
companies['marketcap_billions'] = (companies['marketcap'] / 1e9).round(2)

# Remove duplicates
companies = companies.drop_duplicates(subset='symbol').reset_index(drop=True)

# Standardise text fields
companies['sector']   = companies['sector'].str.strip().str.title()
companies['industry'] = companies['industry'].str.strip().str.title()

print(f"  Clean companies: {len(companies):,} rows")
print(f"\n  Sectors found:")
for sector, count in companies['sector'].value_counts().items():
    print(f"    {sector:<40} {count} companies")


# ── 4. Clean stocks data ────────────────────────────────────────────────────
print("\n[4/6] Cleaning stocks data...")
stocks = stocks_raw.copy()

# Standardise column names
stocks.columns = stocks.columns.str.lower().str.strip()

# Parse dates
stocks['date'] = pd.to_datetime(stocks['date'])

# Convert price/volume columns to numeric
for col in ['open', 'high', 'low', 'close', 'volume', 'adj close']:
    if col in stocks.columns:
        stocks[col] = pd.to_numeric(stocks[col], errors='coerce')

# Drop rows missing close price, date, or symbol
before = len(stocks)
stocks = stocks.dropna(subset=['close', 'date', 'symbol'])
print(f"  Dropped {before - len(stocks):,} rows with missing close/date/symbol")

# Sort by symbol then date for time-series calculations
stocks = stocks.sort_values(['symbol', 'date']).reset_index(drop=True)


# ── 5. Feature engineering ──────────────────────────────────────────────────
print("\n[5/6] Engineering new features...")

# Daily return (percentage change in close price)
stocks['daily_return'] = (
    stocks.groupby('symbol')['close']
    .pct_change()
    .round(6)
)

# Rolling 30-day average volume (proxy for liquidity)
stocks['volume_30d_avg'] = (
    stocks.groupby('symbol')['volume']
    .transform(lambda x: x.rolling(30, min_periods=1).mean())
    .round(0)
)

# Intraday range (high - low as % of open)
stocks['intraday_range_pct'] = (
    ((stocks['high'] - stocks['low']) / stocks['open']) * 100
).round(4)

# Year and month columns for grouping
stocks['year']  = stocks['date'].dt.year
stocks['month'] = stocks['date'].dt.month

print("  Added: daily_return, volume_30d_avg, intraday_range_pct, year, month")

# Filter to 2020 onwards for main analysis
stocks_2020 = stocks[stocks['date'] >= '2020-01-01'].copy()
print(f"\n  Full cleaned stocks:     {len(stocks):,} rows")
print(f"  Post-2020 stocks:        {len(stocks_2020):,} rows")


# ── 6. Save cleaned files ───────────────────────────────────────────────────
print("\n[6/6] Saving cleaned files...")

companies.to_csv(f"{CLEAN_DIR}/companies_clean.csv", index=False)
print(f"  Saved: {CLEAN_DIR}/companies_clean.csv")

stocks_2020.to_csv(f"{CLEAN_DIR}/stocks_2020_clean.csv", index=False)
print(f"  Saved: {CLEAN_DIR}/stocks_2020_clean.csv")

# Also save full stocks for reference
stocks.to_csv(f"{CLEAN_DIR}/stocks_all_clean.csv", index=False)
print(f"  Saved: {CLEAN_DIR}/stocks_all_clean.csv")

print("\n" + "=" * 60)
print("CLEANING COMPLETE")
print("=" * 60)
print("\nQuick summary:")
print(f"  Companies cleaned:  {len(companies):,}")
print(f"  Sectors:            {companies['sector'].nunique()}")
print(f"  Stock records:      {len(stocks_2020):,} (2020 onwards)")
print(f"  Date range:         {stocks_2020['date'].min().date()} to {stocks_2020['date'].max().date()}")
print(f"  Unique tickers:     {stocks_2020['symbol'].nunique()}")
print("\nNext step: run python notebooks/02_eda_analysis.py")
