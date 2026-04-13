"""
S&P 500 Analysis — Script 2: Exploratory Data Analysis
=======================================================
Author: [Your Name]
Description: Loads cleaned data and produces 5 publication-quality
             charts answering the core business questions.
             All charts saved to /charts as PNG files.

Run AFTER 01_data_cleaning.py.

Usage:
    python notebooks/02_eda_analysis.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')


# ── Config ──────────────────────────────────────────────────────────────────
CLEAN_DIR  = "data/clean"
CHARTS_DIR = "charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

# Style settings
plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor':   'white',
    'axes.grid':        True,
    'grid.alpha':       0.4,
    'grid.linestyle':   '--',
    'font.family':      'sans-serif',
    'axes.spines.top':  False,
    'axes.spines.right':False,
})
PALETTE = sns.color_palette("husl", 11)


# ── Load data ────────────────────────────────────────────────────────────────
print("=" * 60)
print("S&P 500 EXPLORATORY DATA ANALYSIS")
print("=" * 60)
print("\nLoading cleaned data...")

companies = pd.read_csv(f"{CLEAN_DIR}/companies_clean.csv")
stocks    = pd.read_csv(f"{CLEAN_DIR}/stocks_2020_clean.csv",
                        parse_dates=['date'])

# Merge sector info onto stocks
df = stocks.merge(
    companies[['symbol', 'sector', 'industry', 'marketcap_billions']],
    on='symbol', how='left'
)
print(f"  Loaded: {len(df):,} rows across {df['symbol'].nunique()} tickers")
print(f"  Date range: {df['date'].min().date()} to {df['date'].max().date()}\n")


# ── Chart 1: Average annual return by sector ─────────────────────────────────
print("[1/5] Chart 1 — Average annual return by sector...")

sector_year = (
    df.groupby(['sector', 'year'])['daily_return']
    .mean()
    .reset_index()
)
sector_year['annual_return_pct'] = (
    sector_year['daily_return'] * 252 * 100
).round(2)

pivot = sector_year.pivot(
    index='sector', columns='year', values='annual_return_pct'
)

fig, ax = plt.subplots(figsize=(14, 7))
x     = np.arange(len(pivot.index))
years = pivot.columns.tolist()
width = 0.8 / len(years)
colors = plt.cm.RdYlGn(np.linspace(0.2, 0.9, len(years)))

for i, (year, color) in enumerate(zip(years, colors)):
    offset = (i - len(years) / 2) * width + width / 2
    bars = ax.bar(x + offset, pivot[year], width * 0.9,
                  label=str(year), color=color, alpha=0.85)

ax.axhline(0, color='black', linewidth=1, linestyle='-', zorder=5)
ax.set_xticks(x)
ax.set_xticklabels(pivot.index, rotation=35, ha='right', fontsize=10)
ax.set_ylabel('Annualised return (%)', fontsize=11)
ax.set_title(
    'Average annualised return by sector (2020–2024)',
    fontsize=14, fontweight='bold', pad=15
)
ax.yaxis.set_major_formatter(mtick.PercentFormatter())
ax.legend(title='Year', bbox_to_anchor=(1.01, 1), loc='upper left')
plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/chart1_sector_returns.png", dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: chart1_sector_returns.png")


# ── Chart 2: Market cap distribution by sector ────────────────────────────────
print("[2/5] Chart 2 — Market cap by sector...")

sector_cap = (
    companies.groupby('sector')['marketcap_billions']
    .sum()
    .sort_values(ascending=True)
)
total = sector_cap.sum()
pct   = (sector_cap / total * 100).round(1)

fig, ax = plt.subplots(figsize=(11, 7))
colors = sns.color_palette("husl", len(sector_cap))
bars = ax.barh(sector_cap.index, sector_cap.values,
               color=colors, height=0.6, edgecolor='white', linewidth=0.5)

for bar, val, p in zip(bars, sector_cap.values, pct.values):
    ax.text(
        bar.get_width() + total * 0.005,
        bar.get_y() + bar.get_height() / 2,
        f"${val:,.0f}B  ({p}%)",
        va='center', fontsize=9.5, color='#333333'
    )

ax.set_xlabel('Total market cap (USD billions)', fontsize=11)
ax.set_title(
    'S&P 500 total market cap by sector',
    fontsize=14, fontweight='bold', pad=15
)
ax.set_xlim(0, sector_cap.max() * 1.3)
ax.xaxis.set_major_formatter(
    mtick.FuncFormatter(lambda x, _: f'${x:,.0f}B')
)
plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/chart2_market_cap_sector.png", dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: chart2_market_cap_sector.png")


# ── Chart 3: Risk vs return scatter ──────────────────────────────────────────
print("[3/5] Chart 3 — Risk vs return scatter...")

stock_summary = (
    df.groupby(['symbol', 'sector'])['daily_return']
    .agg(avg_return='mean', volatility='std')
    .reset_index()
)
stock_summary['annual_return_pct']    = (stock_summary['avg_return'] * 252 * 100).round(2)
stock_summary['annual_vol_pct']       = (stock_summary['volatility'] * np.sqrt(252) * 100).round(2)
stock_summary = stock_summary.dropna()

fig, ax = plt.subplots(figsize=(13, 8))
sectors = sorted(stock_summary['sector'].dropna().unique())
colors  = sns.color_palette("husl", len(sectors))

for sector, color in zip(sectors, colors):
    mask = stock_summary['sector'] == sector
    ax.scatter(
        stock_summary.loc[mask, 'annual_vol_pct'],
        stock_summary.loc[mask, 'annual_return_pct'],
        label=sector, alpha=0.65, color=color, s=45, edgecolors='white', linewidth=0.4
    )

# Reference lines
ax.axhline(0, color='black', linewidth=0.8, linestyle='--', alpha=0.6)
ax.axvline(stock_summary['annual_vol_pct'].median(), color='grey',
           linewidth=0.8, linestyle=':', alpha=0.6, label='Median volatility')

ax.set_xlabel('Annual volatility — standard deviation (%)', fontsize=11)
ax.set_ylabel('Annual return (%)', fontsize=11)
ax.set_title(
    'Risk vs return: every S&P 500 stock (2020–2024)',
    fontsize=14, fontweight='bold', pad=15
)
ax.yaxis.set_major_formatter(mtick.PercentFormatter())
ax.xaxis.set_major_formatter(mtick.PercentFormatter())
ax.legend(bbox_to_anchor=(1.01, 1), loc='upper left', fontsize=9)
plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/chart3_risk_return_scatter.png", dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: chart3_risk_return_scatter.png")


# ── Chart 4: Year-over-year heatmap ──────────────────────────────────────────
print("[4/5] Chart 4 — YoY sector performance heatmap...")

yoy_pivot = sector_year.pivot(
    index='sector', columns='year', values='annual_return_pct'
)
yoy_pivot = yoy_pivot.fillna(0)

fig, ax = plt.subplots(figsize=(11, 7))
sns.heatmap(
    yoy_pivot,
    ax=ax,
    cmap='RdYlGn',
    center=0,
    annot=True,
    fmt='.1f',
    linewidths=0.5,
    linecolor='white',
    cbar_kws={'label': 'Annualised return (%)'},
    annot_kws={'size': 10}
)
ax.set_title(
    'S&P 500 sector returns by year — heatmap',
    fontsize=14, fontweight='bold', pad=15
)
ax.set_xlabel('Year', fontsize=11)
ax.set_ylabel('Sector', fontsize=11)
ax.tick_params(axis='x', rotation=0)
ax.tick_params(axis='y', rotation=0)
plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/chart4_yoy_heatmap.png", dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: chart4_yoy_heatmap.png")


# ── Chart 5: Top 5 stocks per sector ─────────────────────────────────────────
print("[5/5] Chart 5 — Top performers per sector...")

overall = (
    df.groupby(['symbol', 'sector'])['daily_return']
    .mean()
    .reset_index()
)
overall['annual_return_pct'] = (overall['daily_return'] * 252 * 100).round(2)

top5 = (
    overall.sort_values('annual_return_pct', ascending=False)
    .groupby('sector')
    .head(5)
    .reset_index(drop=True)
)

sectors_list = sorted(top5['sector'].dropna().unique())
ncols = 3
nrows = int(np.ceil(len(sectors_list) / ncols))

fig, axes = plt.subplots(nrows, ncols, figsize=(16, nrows * 3.5))
axes = axes.flatten()
colors = sns.color_palette("husl", len(sectors_list))

for idx, (sector, color) in enumerate(zip(sectors_list, colors)):
    ax  = axes[idx]
    sub = top5[top5['sector'] == sector].sort_values(
        'annual_return_pct', ascending=True
    )
    bars = ax.barh(sub['symbol'], sub['annual_return_pct'],
                   color=color, alpha=0.85, height=0.5)
    ax.set_title(sector, fontsize=10, fontweight='bold')
    ax.axvline(0, color='black', linewidth=0.6)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter())
    ax.tick_params(axis='both', labelsize=8)
    for bar, val in zip(bars, sub['annual_return_pct']):
        ax.text(
            bar.get_width() + 0.3,
            bar.get_y() + bar.get_height() / 2,
            f'{val:.1f}%', va='center', fontsize=7.5
        )

for j in range(idx + 1, len(axes)):
    axes[j].set_visible(False)

fig.suptitle(
    'Top 5 performing stocks per sector — avg annual return (2020–2024)',
    fontsize=13, fontweight='bold', y=1.01
)
plt.tight_layout()
plt.savefig(f"{CHARTS_DIR}/chart5_top_performers.png", dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: chart5_top_performers.png")


# ── Summary ──────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("EDA COMPLETE")
print("=" * 60)

best_sector  = sector_year.groupby('sector')['annual_return_pct'].mean().idxmax()
worst_sector = sector_year.groupby('sector')['annual_return_pct'].mean().idxmin()
best_val     = sector_year.groupby('sector')['annual_return_pct'].mean().max()
worst_val    = sector_year.groupby('sector')['annual_return_pct'].mean().min()

print(f"\n  Best sector overall:  {best_sector} ({best_val:.1f}% avg annual return)")
print(f"  Worst sector overall: {worst_sector} ({worst_val:.1f}% avg annual return)")
print(f"\n  5 charts saved to /{CHARTS_DIR}/")
print("\nNext step: run python notebooks/03_sql_analysis.py")
