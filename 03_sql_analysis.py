"""
S&P 500 Analysis — Script 3: SQL Analysis
==========================================
Author: [Your Name]
Description: Loads cleaned data into a local SQLite database and
             runs 6 SQL queries demonstrating JOINs, CTEs,
             GROUP BY aggregations, and window functions (RANK, LAG).

Run AFTER 01_data_cleaning.py.

Usage:
    python notebooks/03_sql_analysis.py
"""

import pandas as pd
import sqlite3
import os
import warnings
warnings.filterwarnings('ignore')


# ── Config ──────────────────────────────────────────────────────────────────
CLEAN_DIR = "data/clean"
DB_PATH   = "sp500.db"


# ── 1. Build the SQLite database ─────────────────────────────────────────────
print("=" * 60)
print("S&P 500 SQL ANALYSIS")
print("=" * 60)

print("\n[Setup] Loading cleaned CSVs into SQLite database...")
companies = pd.read_csv(f"{CLEAN_DIR}/companies_clean.csv")
stocks    = pd.read_csv(f"{CLEAN_DIR}/stocks_2020_clean.csv",
                        parse_dates=['date'])

conn = sqlite3.connect(DB_PATH)
companies.to_sql('companies', conn, if_exists='replace', index=False)
stocks.to_sql('stocks',    conn, if_exists='replace', index=False)

print(f"  Database created: {DB_PATH}")
print(f"  Table 'companies': {len(companies):,} rows")
print(f"  Table 'stocks':    {len(stocks):,} rows")


def run_query(title, query, conn):
    """Helper to print a titled query result."""
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print('─' * 60)
    result = pd.read_sql(query, conn)
    print(result.to_string(index=False))
    return result


# ── Query 1: Sector performance overview ─────────────────────────────────────
run_query(
    "QUERY 1 — Sector performance overview",
    """
    SELECT
        c.sector,
        COUNT(DISTINCT s.symbol)                            AS num_companies,
        ROUND(AVG(s.daily_return) * 252 * 100, 2)          AS avg_annual_return_pct,
        ROUND(AVG(s.marketcap_billions), 2)                 AS avg_market_cap_bn,
        ROUND(MIN(s.close), 2)                              AS min_close,
        ROUND(MAX(s.close), 2)                              AS max_close
    FROM stocks s
    JOIN companies c ON s.symbol = c.symbol
    WHERE s.date >= '2020-01-01'
    GROUP BY c.sector
    ORDER BY avg_annual_return_pct DESC
    """,
    conn
)


# ── Query 2: Best year for each sector ───────────────────────────────────────
run_query(
    "QUERY 2 — Best performing year per sector",
    """
    WITH yearly_returns AS (
        SELECT
            c.sector,
            s.year,
            ROUND(AVG(s.daily_return) * 252 * 100, 2) AS annual_return_pct
        FROM stocks s
        JOIN companies c ON s.symbol = c.symbol
        GROUP BY c.sector, s.year
    ),
    ranked_years AS (
        SELECT
            sector,
            year,
            annual_return_pct,
            RANK() OVER (
                PARTITION BY sector
                ORDER BY annual_return_pct DESC
            ) AS year_rank
        FROM yearly_returns
    )
    SELECT sector, year AS best_year, annual_return_pct
    FROM ranked_years
    WHERE year_rank = 1
    ORDER BY annual_return_pct DESC
    """,
    conn
)


# ── Query 3: Top 3 companies per sector (RANK window function) ───────────────
run_query(
    "QUERY 3 — Top 3 companies per sector by avg return (RANK)",
    """
    WITH company_returns AS (
        SELECT
            s.symbol,
            c.sector,
            ROUND(AVG(s.daily_return) * 252 * 100, 2) AS annual_return_pct,
            ROUND(AVG(s.volume), 0)                    AS avg_volume
        FROM stocks s
        JOIN companies c ON s.symbol = c.symbol
        WHERE s.date >= '2020-01-01'
        GROUP BY s.symbol, c.sector
    ),
    ranked AS (
        SELECT
            symbol,
            sector,
            annual_return_pct,
            avg_volume,
            RANK() OVER (
                PARTITION BY sector
                ORDER BY annual_return_pct DESC
            ) AS rank_in_sector
        FROM company_returns
    )
    SELECT
        rank_in_sector AS rank,
        symbol,
        sector,
        annual_return_pct,
        avg_volume
    FROM ranked
    WHERE rank_in_sector <= 3
    ORDER BY sector, rank_in_sector
    """,
    conn
)


# ── Query 4: Year-over-year growth using LAG ─────────────────────────────────
run_query(
    "QUERY 4 — Year-over-year sector return growth (LAG)",
    """
    WITH yearly AS (
        SELECT
            c.sector,
            s.year,
            ROUND(AVG(s.daily_return) * 252 * 100, 2) AS annual_return_pct
        FROM stocks s
        JOIN companies c ON s.symbol = c.symbol
        GROUP BY c.sector, s.year
    ),
    yoy AS (
        SELECT
            sector,
            year,
            annual_return_pct,
            LAG(annual_return_pct) OVER (
                PARTITION BY sector
                ORDER BY year
            ) AS prev_year_return
        FROM yearly
    )
    SELECT
        sector,
        year,
        annual_return_pct,
        prev_year_return,
        ROUND(annual_return_pct - prev_year_return, 2) AS change_ppt
    FROM yoy
    WHERE prev_year_return IS NOT NULL
    ORDER BY sector, year
    """,
    conn
)


# ── Query 5: Most volatile stocks (standard deviation) ──────────────────────
run_query(
    "QUERY 5 — Top 15 most volatile stocks (2020+)",
    """
    SELECT
        s.symbol,
        c.sector,
        ROUND(AVG(s.daily_return) * 252 * 100, 2)          AS annual_return_pct,
        ROUND(
            AVG(s.daily_return * s.daily_return) -
            AVG(s.daily_return) * AVG(s.daily_return),
        6)                                                   AS return_variance,
        COUNT(s.date)                                        AS trading_days
    FROM stocks s
    JOIN companies c ON s.symbol = c.symbol
    WHERE s.date >= '2020-01-01'
      AND s.daily_return IS NOT NULL
    GROUP BY s.symbol, c.sector
    HAVING trading_days > 200
    ORDER BY return_variance DESC
    LIMIT 15
    """,
    conn
)


# ── Query 6: Market cap concentration (Pareto check) ────────────────────────
run_query(
    "QUERY 6 — Market cap concentration: top 20 companies",
    """
    WITH company_caps AS (
        SELECT
            c.shortname      AS company,
            c.symbol,
            c.sector,
            c.marketcap_billions,
            SUM(c.marketcap_billions) OVER ()  AS total_market_cap
        FROM companies c
        WHERE c.marketcap_billions IS NOT NULL
    )
    SELECT
        company,
        symbol,
        sector,
        marketcap_billions,
        ROUND(marketcap_billions / total_market_cap * 100, 2) AS pct_of_sp500
    FROM company_caps
    ORDER BY marketcap_billions DESC
    LIMIT 20
    """,
    conn
)


# ── Close connection ─────────────────────────────────────────────────────────
conn.close()

print("\n" + "=" * 60)
print("SQL ANALYSIS COMPLETE")
print("=" * 60)
print(f"\n  Database saved at: {DB_PATH}")
print("""
  Queries demonstrated:
    Query 1 — GROUP BY + JOIN + aggregations
    Query 2 — CTE + RANK() window function
    Query 3 — CTE + RANK() PARTITION BY sector
    Query 4 — CTE + LAG() window function
    Query 5 — Variance calculation + HAVING filter
    Query 6 — SUM() OVER() running total window function
""")
print("All done! Your full analysis is ready.")
print("Next step: open Tableau Public and connect to data/clean/stocks_2020_clean.csv")
