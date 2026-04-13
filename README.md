# S&P 500 Sector Performance Analysis (2020–2024)

> **Which sectors recovered fastest post-COVID, and what does the data say about sustained growth?**

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-orange?logo=sqlite&logoColor=white)
![Tableau](https://img.shields.io/badge/Tableau-Public-blue?logo=tableau&logoColor=white)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## Table of Contents
- [Project Overview](#project-overview)
- [Business Questions](#business-questions)
- [Dataset](#dataset)
- [Tools Used](#tools-used)
- [Project Structure](#project-structure)
- [Key Findings](#key-findings)
- [Visualisations](#visualisations)
- [How to Run](#how-to-run)
- [Tableau Dashboard](#tableau-dashboard)
- [Limitations & Next Steps](#limitations--next-steps)

---

## Project Overview

The COVID-19 pandemic caused unprecedented disruption across global financial markets in early 2020. Different sectors of the S&P 500 experienced vastly different levels of impact, recovery speed, and sustained performance.

This project analyses historical stock price and company data for all S&P 500 companies from **January 2020 to December 2024** to identify which sectors bounced back fastest, which delivered the strongest sustained returns, and whether risk (volatility) was rewarded with higher returns.

The analysis follows a full data analyst workflow: **raw data → cleaning → SQL analysis → Python EDA → Tableau dashboard → business recommendations**.

---

## Business Questions

1. Which sectors delivered the strongest average annual returns between 2020–2024?
2. How did year-over-year sector performance shift post-pandemic recovery?
3. Which individual companies are outliers — significantly outperforming or underperforming their sector?
4. Is there a meaningful relationship between stock volatility and investor returns?
5. Which sectors carry the highest market capitalisation weight in the S&P 500?

---

## Dataset

| File | Source | Description |
|------|--------|-------------|
| `sp500_companies.csv` | [Kaggle](https://www.kaggle.com/datasets/andrewmvd/sp-500-stocks) | Company name, ticker, sector, industry, market cap |
| `sp500_stocks.csv` | [Kaggle](https://www.kaggle.com/datasets/andrewmvd/sp-500-stocks) | Daily OHLCV price data for all 500 companies |

- **Rows (stocks):** ~1.8 million rows of daily price data
- **Date range:** 2014–2024 (this project focuses on 2020 onwards)
- **Companies:** 503 tickers across 11 GICS sectors

---

## Tools Used

| Tool | Purpose |
|------|---------|
| **Python (Pandas, NumPy)** | Data cleaning, feature engineering |
| **Matplotlib, Seaborn** | Exploratory data analysis & charts |
| **SQLite + SQL** | Aggregations, window functions, CTEs |
| **Tableau Public** | Interactive dashboard |
| **Jupyter Notebook** | Development environment |

---

## Project Structure

```
sp500-analysis/
│
├── data/
│   ├── raw/
│   │   ├── sp500_companies.csv       ← original download
│   │   └── sp500_stocks.csv          ← original download
│   └── clean/
│       ├── companies_clean.csv       ← output of 01_data_cleaning.py
│       └── stocks_2020_clean.csv     ← output of 01_data_cleaning.py
│
├── notebooks/
│   ├── 01_data_cleaning.py           ← cleaning & feature engineering
│   ├── 02_eda_analysis.py            ← EDA & visualisations
│   └── 03_sql_analysis.py            ← SQL queries via SQLite
│
├── charts/                           ← saved PNG charts from EDA
│   ├── chart1_sector_returns.png
│   ├── chart2_market_cap_sector.png
│   ├── chart3_risk_return_scatter.png
│   ├── chart4_yoy_heatmap.png
│   └── chart5_top_performers.png
│
├── sp500.db                          ← SQLite database (auto-generated)
├── requirements.txt
└── README.md
```

---

## Key Findings

### 1. Technology and Consumer Discretionary led post-COVID recovery
Technology stocks posted the strongest average annual returns in 2020 and 2021, driven by the digital acceleration during lockdowns. Consumer Discretionary (led by e-commerce and delivery) followed closely behind.

### 2. Energy sector: worst crash, fastest bounce
Energy was the hardest-hit sector in early 2020 (oil prices briefly went negative). However, it delivered the **highest average returns in 2022** as commodity prices surged post-lockdown — making it the most volatile sector across the full period.

### 3. High volatility does not guarantee high returns
The risk-return scatter plot shows that many high-volatility stocks in speculative sectors (Biotech, Energy) delivered **below-average returns** relative to their risk. In contrast, several Technology companies achieved strong returns with moderate volatility — the most efficient risk-reward profile.

### 4. Healthcare and Utilities: slow but steady
Healthcare and Utilities consistently delivered moderate, positive returns across all five years — with the **lowest volatility** of all sectors. These are the "defensive" picks that held value during downturns.

### 5. Market cap is heavily concentrated
The top 3 sectors (Technology, Healthcare, Financials) account for over **55% of total S&P 500 market capitalisation**, meaning index performance is disproportionately driven by a small number of mega-cap tech stocks.

---

## Visualisations

*Charts generated in `02_eda_analysis.py` and saved to `/charts`*

### Average annual return by sector
![Sector Returns](charts/chart1_sector_returns.png)

### Market cap distribution across sectors
![Market Cap](charts/chart2_market_cap_sector.png)

### Risk vs return — every S&P 500 stock
![Risk Return](charts/chart3_risk_return_scatter.png)

### Year-over-year sector performance heatmap
![YoY Heatmap](charts/chart4_yoy_heatmap.png)

### Top 5 performers within each sector
![Top Performers](charts/chart5_top_performers.png)

---

## How to Run

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/sp500-analysis.git
cd sp500-analysis
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Download the dataset
Download both CSV files from [Kaggle](https://www.kaggle.com/datasets/andrewmvd/sp-500-stocks) and place them in `data/raw/`.

### 4. Run the scripts in order
```bash
# Step 1: Clean the data
python notebooks/01_data_cleaning.py

# Step 2: Run EDA and generate charts
python notebooks/02_eda_analysis.py

# Step 3: Run SQL analysis
python notebooks/03_sql_analysis.py
```

All cleaned files and charts will be generated automatically.

---

## Tableau Dashboard

**[View the live dashboard on Tableau Public →](https://public.tableau.com/YOUR_LINK_HERE)**

The dashboard includes:
- KPI summary cards (best/worst sector, avg return, total market cap analysed)
- Interactive sector filter
- Sector return trend lines (2020–2024)
- Risk vs return scatter plot with sector highlighting
- Top 10 individual stock performers table

---

## Limitations & Next Steps

**Limitations:**
- Analysis uses daily closing prices only — intraday volatility is not captured
- Market cap figures are from dataset snapshot date, not adjusted for each year
- Does not account for dividends — total return would differ from price return
- S&P 500 composition changes over time (companies added/removed); this dataset uses a fixed list

**If I extended this project I would:**
- Incorporate dividend data for total return analysis
- Add a simple regression model to predict which sector characteristics correlate with next-year performance
- Connect to a live data API (Yahoo Finance / Alpha Vantage) for real-time updates
- Build a Streamlit web app to make the dashboard self-service

---

## About

Built as part of my data analyst portfolio. This project demonstrates end-to-end analysis skills including data cleaning, SQL querying, Python visualisation, and business storytelling.

**Connect with me:** [LinkedIn](https://linkedin.com/in/YOUR_PROFILE) | [Kaggle](https://kaggle.com/YOUR_PROFILE)
