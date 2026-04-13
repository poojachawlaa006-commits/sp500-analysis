# Tableau Dashboard — Build Guide
## S&P 500 Sector Performance Analysis

Follow these steps after running the Python scripts to build
a 3-sheet interactive Tableau dashboard.

---

## Data Connection

1. Open Tableau Public (free)
2. Click "Connect to Data" → Text file
3. Navigate to `data/clean/stocks_2020_clean.csv`
4. Also connect `companies_clean.csv` — join on `symbol = symbol`

---

## Sheet 1: Sector Return Trend Lines

**Chart type:** Line chart

**Setup:**
- Drag `Date` to Columns → right-click → select "Year" (or Quarter)
- Drag `Daily Return` to Rows
- Right-click `Daily Return` → Measure → Average
- Create a calculated field: `Annual Return % = AVG([Daily Return]) * 252 * 100`
- Drag `Sector` to Color shelf
- Add `Sector` as a filter → show filter as a multi-select dropdown

**Title:** "Average annualised return by sector (2020–2024)"

**Insight annotation:** Click on the Energy sector line peak
and add a text annotation: "Energy peaked in 2022 as
commodity prices surged post-lockdown"

---

## Sheet 2: Risk vs Return Scatter Plot

**Chart type:** Scatter plot

**Setup:**
- Create two calculated fields:
  - `Annual Return % = AVG([Daily Return]) * 252 * 100`
  - `Annual Volatility % = WINDOW_STDEV(SUM([Daily Return])) * SQRT(252) * 100`
- Drag `Annual Volatility %` to Columns
- Drag `Annual Return %` to Rows
- Change mark type to Circle
- Drag `Sector` to Color
- Drag `Symbol` to Detail (so each dot = one stock)
- Add a reference line on Rows at Y=0 (zero return line)

**Title:** "Risk vs return — every S&P 500 stock"

---

## Sheet 3: Sector Market Cap Bar Chart

**Chart type:** Horizontal bar chart

**Setup:**
- Connect to `companies_clean.csv`
- Drag `Sector` to Rows
- Drag `Marketcap Billions` to Columns → SUM
- Sort descending by SUM(Marketcap Billions)
- Drag `Marketcap Billions` to Label → Format as $0.0B
- Color by sector

**Title:** "Total market cap by sector (S&P 500)"

---

## Dashboard Assembly

1. Click "New Dashboard" at the bottom
2. Set size to "Automatic" or 1200 x 800
3. Drag all 3 sheets onto the dashboard canvas
4. Layout suggestion:
   - Top row: 4 KPI number tiles (use text objects)
     - Best sector, Worst sector, Total market cap, Date range
   - Middle: Sheet 1 (trend lines) — full width
   - Bottom left: Sheet 2 (scatter) | Bottom right: Sheet 3 (bar chart)
5. Add a Sector filter connected to all sheets:
   - Click dropdown on filter → Apply to Worksheets → All using this data source

---

## KPI Tiles (top of dashboard)

Add 4 text boxes manually with these values (update from your output):

| KPI | Value |
|-----|-------|
| Best performing sector | Technology |
| Worst performing sector | Communication Services |
| Years analysed | 2020 – 2024 |
| Companies included | 503 |

---

## Publishing

1. File → Save to Tableau Public
2. Sign in to your free Tableau Public account
3. After publishing, copy the share URL
4. Paste it into your README.md under "Tableau Dashboard"

---

## Tips

- Use a consistent colour palette matching your Python charts
- Add a dashboard title and your name/date in a text box
- Make sure the sector filter works across all 3 sheets
- Add tooltips to the scatter plot: Symbol, Sector, Return %, Volatility %
