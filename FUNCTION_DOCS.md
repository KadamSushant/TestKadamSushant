# FinancialSummary — Function Reference

Portable documentation for reusing the functions below in other projects.
All functions depend on `pandas`, `plotly`, and (where noted) `streamlit`.

---

## Table of Contents

1. [Application Entry Point](#application-entry-point)
   - [main](#main)
2. [Utility / Helper Functions](#utility--helper-functions)
   - [to_datetime_excel](#to_datetime_excel)
   - [fiscal_year_label](#fiscal_year_label)
   - [fiscal_year_end_dt](#fiscal_year_end_dt)
   - [format_labels](#format_labels)
3. [Data Preparation](#data-preparation)
   - [process_portfolio_by_symbol](#process_portfolio_by_symbol)
   - [portfolio_monthly_summary](#portfolio_monthly_summary)
4. [52-Week Analysis](#52-week-analysis)
   - [buy_sell_52week_trend](#buy_sell_52week_trend)
   - [buy_sell_52week_analytics](#buy_sell_52week_analytics)
   - [plot_behaviour_scatter](#plot_behaviour_scatter)
4. [Chart / Visualization](#chart--visualization)
   - [mapgraph](#mapgraph)
   - [renederchart](#renederchart)
   - [rendersunb](#rendersunb)

---

## Application Entry Point

### `main`

```python
def main():
```

**Purpose**  
Top-level Streamlit application controller. Wires together all data sources, cleans
the uploaded portfolio, filters dividends to the holding period of each stock, and
orchestrates every visualization and analysis section of the dashboard.

**Parameters**  
None — all inputs are collected through Streamlit UI widgets and hardcoded file paths.

**Returns**  
None — renders directly to the Streamlit page.

**External files read at startup (hardcoded)**

| File                      | Variable        | Description                                             |
|---------------------------|-----------------|---------------------------------------------------------|
| `Clean-Dividend.xlsx`     | `cdivdf`        | Dividend event history; column `Event Date` renamed to `EventDate` |
| `clean_z_trans_sector.csv`| `sect_raw`      | Symbol → Industry/Sector mapping                        |
| `nifty-updated.csv`       | `nifty_df`      | NIFTY daily OHLC + 52-week high/low                    |

**User-supplied input**

| Widget                   | Variable      | Description                                   |
|--------------------------|---------------|-----------------------------------------------|
| `st.file_uploader` (CSV) | `upload_file` | Portfolio transaction export from the broker  |

**Execution flow**

```
startup
│
├── Read Clean-Dividend.xlsx        → cdivdf
│     └── to_datetime_excel(EventDate)
│
├── Read clean_z_trans_sector.csv   → sect_raw
├── Read nifty-updated.csv          → nifty_df
│
└── [on file upload]
      │
      ├── load_transactions(upload_file) → df
      ├── clean_portfolio(df)            → portdf
      ├── portdf.rename(columns)
      ├── portdf.merge(sect_raw, on="Symbol")   — add Industry column
      │
      ├── Compute earliest_trade per Symbol
      ├── Filter cdivdf → cdiv_filtered         — keep only dividends after first trade
      │
      ├── mapgraph(portdf)                       — trend / industry / sunburst charts
      ├── calporttran(portdf, cdiv_filtered)     — dividend income analysis
      ├── buy_sell_52week_trend(portdf, nifty_df, threshold_pct=0.05)
      └── buy_sell_52week_analytics(portdf, nifty_df, windows=5, thresholds=[0.01,0.02,0.03])
```

**Dividend filtering logic**  
Only dividend events on or after the investor's **first trade date** for that symbol
are kept. This prevents crediting dividends earned before the position was opened.

```python
earliest_trade = portdf.groupby("Symbol")["TradeDate"].min().to_dict()

mask = cdivdf.apply(
    lambda row: (row["Symbol"] in earliest_trade)
                and (row["EventDate"] >= earliest_trade[row["Symbol"]]),
    axis=1
)
cdiv_filtered = cdivdf[mask].copy()
```

**Dependencies**

| Library / Function          | Purpose                                      |
|-----------------------------|----------------------------------------------|
| `streamlit`                 | UI widgets and page layout                   |
| `pandas`                    | DataFrame operations                         |
| `to_datetime_excel`         | Parse Excel serial dates in dividend file    |
| `clean_portfolio`           | Normalize raw broker CSV                     |
| `mapgraph`                  | Render trend / industry / sunburst charts    |
| `calporttran`               | Compute dividend income per symbol           |
| `buy_sell_52week_trend`     | 52-week proximity behaviour chart            |
| `buy_sell_52week_analytics` | Momentum, histogram, sensitivity analysis    |

**Page configuration (set once at module level)**

```python
st.set_page_config(
    page_title="Financial Summary",
    page_icon="!!",
    layout="wide"
)
```

**Adapting to another project**

| What to change                           | Why                                                        |
|------------------------------------------|------------------------------------------------------------|
| File paths (`Clean-Dividend.xlsx`, etc.) | Point to your own data sources                             |
| `threshold_pct` in `buy_sell_52week_trend` | Tune the 52W proximity band for your analysis preference |
| `windows` / `thresholds` in `buy_sell_52week_analytics` | Adjust rolling window and sensitivity bands     |
| Replace `st.file_uploader` with `pd.read_csv(path)` | Use when running as a script instead of a web app |

**Minimal standalone version (no Streamlit)**

```python
import pandas as pd

portdf   = pd.read_csv("portfolio.csv")
nifty_df = pd.read_csv("nifty-updated.csv")
cdivdf   = pd.read_excel("Clean-Dividend.xlsx", engine="openpyxl")
sect_raw = pd.read_csv("clean_z_trans_sector.csv")

cdivdf["EventDate"] = to_datetime_excel(cdivdf["Event Date"])
cdivdf = cdivdf.dropna(subset=["EventDate"])

portdf = portdf.rename(columns={"Trade Date": "TradeDate", "Trade Type": "TradeType"})
portdf = portdf.merge(sect_raw, on="Symbol", how="left")
portdf["Industry"] = portdf["Industry"].fillna("NA")

earliest_trade = portdf.groupby("Symbol")["TradeDate"].min().to_dict()
mask = cdivdf.apply(
    lambda row: (row["Symbol"] in earliest_trade)
                and (row["EventDate"] >= earliest_trade[row["Symbol"]]), axis=1
)
cdiv_filtered = cdivdf[mask].copy()

# Then call individual analysis functions as needed
```

---

## Utility / Helper Functions

### `to_datetime_excel`

```python
def to_datetime_excel(series: pd.Series) -> pd.Series:
```

**Purpose**  
Converts a pandas Series that may contain either Excel serial date numbers (integers)
or general date-like strings to proper `datetime64` values.  
Handles the common situation where Excel exports dates as numeric serials
(days since 1899-12-30).

**Parameters**

| Name   | Type          | Description                                     |
|--------|---------------|-------------------------------------------------|
| series | `pd.Series`   | Column of raw date values — numeric or string   |

**Returns**  
`pd.Series` of `datetime64[ns]`, with unparseable entries as `NaT`.

**Dependencies**  
`pandas`, `pandas.api.types.is_numeric_dtype`

**Usage**

```python
from pandas.api.types import is_numeric_dtype
import pandas as pd

def to_datetime_excel(series: pd.Series) -> pd.Series:
    if is_numeric_dtype(series):
        return pd.to_datetime(series, unit="D", origin="1899-12-30", errors="coerce")
    return pd.to_datetime(series, errors="coerce")

# Example
df["EventDate"] = to_datetime_excel(df["EventDate"])
df = df.dropna(subset=["EventDate"])
```

**Notes**
- Safe to call on any mixed-type date column — it checks the dtype first.
- The Excel serial origin is `1899-12-30` (Microsoft's standard, including the 1900 leap-year bug offset).

---

### `fiscal_year_label`

```python
def fiscal_year_label(dt: pd.Timestamp) -> str:
```

**Purpose**  
Returns an Indian Financial Year label (April–March cycle) for a given date.

**Parameters**

| Name | Type            | Description                |
|------|-----------------|----------------------------|
| dt   | `pd.Timestamp`  | Any valid pandas Timestamp  |

**Returns**  
`str` — label in the form `"FY2024-25"`.

**Dependencies**  
`pandas`

**Usage**

```python
def fiscal_year_label(dt: pd.Timestamp) -> str:
    y = dt.year
    return f"FY{y}-{str(y+1)[-2:]}" if dt.month >= 4 else f"FY{y-1}-{str(y)[-2:]}"

# Example
import pandas as pd
fiscal_year_label(pd.Timestamp("2024-11-15"))   # → "FY2024-25"
fiscal_year_label(pd.Timestamp("2024-02-01"))   # → "FY2023-24"

# Vectorize over a DataFrame column
df["FY"] = df["TradeDate"].apply(fiscal_year_label)
```

**Notes**
- Months April (4) through March (3) define the FY.
- Only the last two digits of the end year are used in the label (e.g. `FY2024-25`, not `FY2024-2025`).

---

### `fiscal_year_end_dt`

```python
def fiscal_year_end_dt(fy_label: str) -> pd.Timestamp:
```

**Purpose**  
Given a Financial Year label string, returns the exact FY-end date (31 March of the closing year).

**Parameters**

| Name     | Type  | Description                          |
|----------|-------|--------------------------------------|
| fy_label | `str` | Label in the form `"FY2024-25"`      |

**Returns**  
`pd.Timestamp` — always 31 March of the FY's closing year.

**Dependencies**  
`pandas`

**Usage**

```python
def fiscal_year_end_dt(fy_label: str) -> pd.Timestamp:
    sy = int(fy_label[2:6])
    ey = int(fy_label[-2:])
    ey_full = (sy // 100) * 100 + ey
    return pd.Timestamp(year=ey_full, month=3, day=31)

# Example
fiscal_year_end_dt("FY2024-25")   # → Timestamp('2025-03-31')
fiscal_year_end_dt("FY2099-00")   # → Timestamp('2100-03-31')
```

**Notes**
- The century is inferred from the start year (`sy // 100 * 100`), so it handles century boundaries correctly.
- Pairs naturally with `fiscal_year_label` to create a full FY pipeline.

---

### `format_labels`

```python
def format_labels(values) -> list[str]:
```

**Purpose**  
Formats a sequence of numeric currency values into compact Indian-style labels
(`₹K` for thousands, `₹L` for lakhs). Intended for Plotly bar chart text annotations.

**Parameters**

| Name   | Type                          | Description                              |
|--------|-------------------------------|------------------------------------------|
| values | iterable of `int` / `float`   | Raw monetary values (₹)                 |

**Returns**  
`list[str]` — same length as input. Zero values become an empty string `""`.

**Dependencies**  
None (pure Python)

**Thresholds**

| Value range    | Format example |
|----------------|----------------|
| `0`            | `""`           |
| `< 1,00,000`   | `"₹45K"`       |
| `≥ 1,00,000`   | `"₹1.2L"`      |

**Usage**

```python
def format_labels(values):
    formatted = []
    for x in values:
        if x == 0:
            formatted.append("")
        elif x < 100000:
            formatted.append(f"₹{x/1000:.0f}K")
        else:
            formatted.append(f"₹{x/100000:.1f}L")
    return formatted

# Example with Plotly
fig.add_trace(go.Bar(
    x=df["Buy Value"],
    y=df["Label"],
    text=format_labels(df["Buy Value"]),
    textposition="outside"
))
```

---

## Data Preparation

### `process_portfolio_by_symbol`

```python
def process_portfolio_by_symbol(df: pd.DataFrame) -> pd.DataFrame:
```

**Purpose**  
Standardizes raw portfolio transaction data and returns it sorted by Symbol and date.
Acts as a cleaning step before any downstream aggregation or analysis.

**Parameters**

| Name | Type           | Description                                                      |
|------|----------------|------------------------------------------------------------------|
| df   | `pd.DataFrame` | Raw portfolio transactions (see required columns below)         |

**Required Input Columns**

| Column       | Expected type | Notes                            |
|--------------|---------------|----------------------------------|
| `Trade Date` | str / datetime | Will be coerced to `datetime64` |
| `Symbol`     | str           | Ticker symbol                    |
| `Quantity`   | numeric       | Number of shares                 |
| `Price`      | numeric       | Price per share                  |
| `Trade Type` | str           | `"buy"` / `"sell"` (any case)   |

**Returns**  
`pd.DataFrame` — cleaned copy, sorted by `['Symbol', 'Trade Date']`, index reset.

**Transformations applied**

| Column       | Transformation                               |
|--------------|----------------------------------------------|
| `Trade Date` | `pd.to_datetime`, invalid → dropped          |
| `Symbol`     | `.strip().upper()`                           |
| `Quantity`   | numeric coercion → NaN filled with 0 → `int` |
| `Price`      | numeric coercion → NaN filled with `0.0`     |
| `Trade Type` | `.strip().lower()`                           |

**Dependencies**  
`pandas`

**Usage**

```python
clean_df = process_portfolio_by_symbol(raw_df)
# Use clean_df for further aggregation or analysis
```

---

### `portfolio_monthly_summary`

```python
def portfolio_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
```

**Purpose**  
Aggregates portfolio transactions into a monthly summary per stock symbol.
Produces total trade value, total quantity, average price, and transaction count
for each (Symbol, Year, Month) combination.

**Parameters**

| Name | Type           | Description                               |
|------|----------------|-------------------------------------------|
| df   | `pd.DataFrame` | Portfolio transactions (see columns below)|

**Required Input Columns**

`Trade Date`, `Symbol`, `Quantity`, `Price`

**Returns**  
`pd.DataFrame` with columns:

| Column              | Description                                    |
|---------------------|------------------------------------------------|
| `Symbol`            | Stock ticker                                   |
| `Year`              | Calendar year (int)                            |
| `Month`             | Month number 1–12 (int)                        |
| `Month_Year`        | Formatted label e.g. `"Jan-2024"`              |
| `Month_Name`        | Full month name e.g. `"January"`               |
| `Total_Summation`   | Sum of `Quantity × Price` for the month        |
| `Total_Quantity`    | Sum of shares traded in the month              |
| `Avg_Price`         | Mean price during the month                    |
| `Transaction_Count` | Number of individual trade rows in the month   |

**Raises**  
`ValueError` if any required column is missing.

**Dependencies**  
`pandas`

**Usage**

```python
summary = portfolio_monthly_summary(portfolio_df)

# Filter for one stock
reliance = summary[summary["Symbol"] == "RELIANCE"]
print(reliance.head())
```

**Notes**
- Both buy and sell transactions are combined into the aggregation. If you need separate buy/sell summaries, filter `df` before calling.
- The function does not require a `Trade Type` column.

---

## 52-Week Analysis

### `buy_sell_52week_trend`

```python
def buy_sell_52week_trend(portdf, nifty_df, threshold_pct):
```

**Purpose**  
Classifies each trading day as one of four behavioural zones based on whether the
investor was buying or selling while the NIFTY index was near its 52-week high or low.
Renders a Plotly scatter chart and a summary dataframe inside a Streamlit app.

**Parameters**

| Name           | Type           | Description                                                         |
|----------------|----------------|---------------------------------------------------------------------|
| `portdf`       | `pd.DataFrame` | Portfolio transactions — must have `TradeDate`, `TradeType`, `Quantity`, `Price` |
| `nifty_df`     | `pd.DataFrame` | NIFTY daily data — must have `Date` (dd-mm-YYYY), `Close`, `52wkH`, `52wkL` |
| `threshold_pct`| `float`        | Proximity threshold as a decimal (e.g. `0.05` = within 5% of 52W high/low) |

**Internal pipeline**

1. Computes daily `Buy Value`, `Sell Value`, and `net = Buy - Sell` from `portdf`.
2. Merges with `nifty_df` on date.
3. Flags `Near_52W_High` when `net > 0` and NIFTY Close is within `threshold_pct` of 52W High.
4. Flags `Near_52W_Low` when `net < 0` and NIFTY Close is within `threshold_pct` of 52W Low.
5. Assigns a `Behaviour` label to each row (`"Buy near 52W High"`, `"Buy near 52W Low"`, `"Sell near 52W Low"`, `"Sell near 52W High"`, `"Neutral"`).
6. Plots highlighted markers on a Plotly figure and calls [`plot_behaviour_scatter`](#plot_behaviour_scatter).

**Output columns added to internal `tranval` DataFrame**

| Column              | Meaning                                                   |
|---------------------|-----------------------------------------------------------|
| `net`               | Net buy/sell value for the day                            |
| `Near_52W_High`     | Bool — buying while near 52W high                        |
| `Near_52W_Low`      | Bool — selling while near 52W low                        |
| `Buy_Near_52W_High` | Bool                                                      |
| `Buy_Near_52W_Low`  | Bool                                                      |
| `Sell_Near_52W_Low` | Bool                                                      |
| `Sell_Near_52W_High`| Bool                                                      |
| `Behaviour`         | String label (one of 5 categories)                       |

**Streamlit output**
- Scatter chart: "Buying / Selling Trend vs 52-Week High & Low"
- `st.dataframe` of the merged daily summary
- Calls `plot_behaviour_scatter` for a second detailed view

**Dependencies**  
`pandas`, `plotly.graph_objects`, `streamlit`

**Usage**

```python
buy_sell_52week_trend(portdf, nifty_df, threshold_pct=0.05)
```

**Reuse without Streamlit**  
Remove the `st.*` calls and `plot_behaviour_scatter(tranval)` call at the end.
The function returns `None` — capture `tranval` by refactoring the return value.

---

### `buy_sell_52week_analytics`

```python
def buy_sell_52week_analytics(portdf, nifty_df, windows=5, thresholds=[0.01, 0.02, 0.03]):
```

**Purpose**  
Extended analytics companion to `buy_sell_52week_trend`. Adds:
- A rolling momentum score (rolling mean of net buy/sell).
- A dual-axis chart: Net Buy/Sell vs NIFTY Close.
- A momentum score line chart.
- A histogram of buy vs sell intensity distribution.
- A sensitivity table showing how many buy/sell-near-52W events occur at different proximity thresholds.

**Parameters**

| Name         | Type           | Description                                                           |
|--------------|----------------|-----------------------------------------------------------------------|
| `portdf`     | `pd.DataFrame` | Portfolio transactions (same schema as `buy_sell_52week_trend`)      |
| `nifty_df`   | `pd.DataFrame` | NIFTY daily data (same schema as `buy_sell_52week_trend`)            |
| `windows`    | `int`          | Rolling window size in days for the momentum score (default: `5`)    |
| `thresholds` | `list[float]`  | Proximity thresholds to test in sensitivity analysis (default: `[0.01, 0.02, 0.03]`) |

**Charts rendered (Streamlit)**

| Chart key            | Title                                    |
|----------------------|------------------------------------------|
| `net_vs_index`       | Net Buy/Sell vs NIFTY Close (dual-axis)  |
| `momentum_score`     | N-Day Momentum Score (Rolling Net Buy)   |
| `histogram_bs`       | Distribution: Buy vs Sell Intensity      |

**Sensitivity table columns**

| Column              | Meaning                                               |
|---------------------|-------------------------------------------------------|
| `Threshold %`       | Proximity band (e.g. `"1%"`)                         |
| `Buy near 52W High` | Count of buy days within this band of 52W high       |
| `Sell near 52W Low` | Count of sell days within this band of 52W low       |

**Dependencies**  
`pandas`, `plotly.graph_objects`, `streamlit`

**Usage**

```python
buy_sell_52week_analytics(
    portdf,
    nifty_df,
    windows=5,
    thresholds=[0.01, 0.02, 0.03, 0.05]
)
```

---

### `plot_behaviour_scatter`

```python
def plot_behaviour_scatter(tranval):
```

**Purpose**  
Renders a Plotly scatter chart that maps each trade-day onto a behavioural category
using distinct marker shapes and colours. Intended to be called after
`buy_sell_52week_trend` has added a `Behaviour` column to `tranval`.

**Parameters**

| Name     | Type           | Description                                                                      |
|----------|----------------|----------------------------------------------------------------------------------|
| `tranval`| `pd.DataFrame` | Daily aggregated frame produced inside `buy_sell_52week_trend`. Must contain `TradeDate`, `net`, and `Behaviour` columns. |

**Behaviour → Marker mapping**

| Behaviour           | Color       | Symbol         |
|---------------------|-------------|----------------|
| Buy near 52W High   | green       | triangle-up    |
| Buy near 52W Low    | darkgreen   | circle         |
| Sell near 52W High  | orange      | triangle-down  |
| Sell near 52W Low   | red         | x              |

**Dependencies**  
`plotly.graph_objects`, `streamlit`

**Usage**

```python
# Called internally by buy_sell_52week_trend, or standalone:
plot_behaviour_scatter(tranval)
```

**Reuse without Streamlit**  
Replace `st.plotly_chart(fig, ...)` with `fig.show()` or `fig.write_html("output.html")`.

---

## Chart / Visualization

### `mapgraph`

```python
def mapgraph(merged_df):
```

**Purpose**  
Entry-point chart orchestrator for portfolio trade data. Prepares derived date/value
columns, computes monthly and industry-level buy/sell summaries, then delegates
rendering to `renederchart` and `rendersunb`.

**Parameters**

| Name        | Type           | Description                                                                     |
|-------------|----------------|---------------------------------------------------------------------------------|
| `merged_df` | `pd.DataFrame` | Portfolio transactions with columns: `TradeDate`, `TradeType`, `Quantity`, `Price`, `Industry` |

**Derived columns added internally**

| Column         | Description                                  |
|----------------|----------------------------------------------|
| `Month_Group`  | `"November 2024"` — for grouping             |
| `Trade_Month`  | `"November"` — month name                   |
| `Trade_Year`   | `"2024"` — year as string                   |
| `Month_Year`   | Period start as `Timestamp` (for sorting)    |
| `Trade_Value`  | `Quantity × Price` (rounded to 2 dp)         |

**Streamlit interaction**  
Renders a `st.radio` with four trend types: `"Financial Year"`, `"Monthly"`,
`"Industry Wise"`, `"FY With Industry"`. The selected type is passed to `renederchart`.

**Dependencies**  
`pandas`, `streamlit`, calls [`renederchart`](#renederchart), [`rendersunb`](#rendersunb)

**Usage**

```python
mapgraph(portdf)   # portdf must already contain an "Industry" column
```

---

### `renederchart`

```python
def renederchart(monthly_trend, industry_summary, trend_type, unique_years, monthly_summary):
```

**Purpose**  
Renders the appropriate horizontal bar chart based on the `trend_type` selection
from `mapgraph`. Covers four views: Financial Year, Monthly, Industry Wise,
and FY-with-Industry breakdown.

**Parameters**

| Name              | Type           | Description                                                                |
|-------------------|----------------|----------------------------------------------------------------------------|
| `monthly_trend`   | `pd.DataFrame` | Monthly totals with `Month_Group` (datetime), `Month_Label`, `Buy Value`, `Sell Value` |
| `industry_summary`| `pd.DataFrame` | Industry totals with `Industry`, `Buy Value`, `Sell Value`                |
| `trend_type`      | `str`          | One of `"Financial Year"`, `"Monthly"`, `"Industry Wise"`, `"FY With Industry"` |
| `unique_years`    | `int`          | Number of distinct calendar years — used to scale chart height            |
| `monthly_summary` | `pd.DataFrame` | Multi-indexed source frame with `Month_Group` and `Industry` — used for `"FY With Industry"` view |

**Chart rendered per `trend_type`**

| `trend_type`       | Chart                                         | Plotly key          |
|--------------------|-----------------------------------------------|---------------------|
| `"Financial Year"` | Grouped horizontal bar by FY                 | `fy_chart`          |
| `"Monthly"`        | Grouped horizontal bar by month              | `monthly_chart`     |
| `"Industry Wise"`  | Grouped horizontal bar by industry          | `industry_chart`    |
| `"FY With Industry"`| One grouped horizontal bar per FY (loop)  | `fy_industry_chart_{fy}` |

**Dependencies**  
`pandas`, `plotly.graph_objects`, `streamlit`,  
calls [`fiscal_year_label`](#fiscal_year_label), [`format_labels`](#format_labels)

**Usage**

```python
# Called by mapgraph — can also be called standalone:
renederchart(monthly_trend, industry_summary, "Financial Year", 3, monthly_summary)
```

---

### `rendersunb`

```python
def rendersunb(merged_df):
```

**Purpose**  
Renders a Plotly sunburst chart showing trade value hierarchically:  
**Year → Month → Industry → Stock Symbol**.

**Parameters**

| Name        | Type           | Description                                                                      |
|-------------|----------------|----------------------------------------------------------------------------------|
| `merged_df` | `pd.DataFrame` | Portfolio frame with columns: `Trade_Year`, `Trade_Month`, `Industry`, `Symbol`, `Trade_Value` |

**Notes**
- `Trade_Year`, `Trade_Month` should already exist (added by `mapgraph`).
- `Trade_Value` should be `Quantity × Price`.
- Chart dimensions: 1200 × 900 px.

**Dependencies**  
`pandas`, `plotly.express`, `streamlit`

**Usage**

```python
# Called by mapgraph — can also be called standalone:
rendersunb(merged_df)
```

**Reuse without Streamlit**  
Replace `st.plotly_chart(fig)` with `fig.show()`.

---

## Dependency Summary

| Library                    | Used by                                                        |
|----------------------------|----------------------------------------------------------------|
| `pandas`                   | All functions                                                  |
| `pandas.api.types`         | `to_datetime_excel`                                            |
| `plotly.graph_objects`     | `buy_sell_52week_trend`, `buy_sell_52week_analytics`, `plot_behaviour_scatter`, `renederchart` |
| `plotly.express`           | `rendersunb`                                                   |
| `streamlit`                | `buy_sell_52week_trend`, `buy_sell_52week_analytics`, `plot_behaviour_scatter`, `mapgraph`, `renederchart`, `rendersunb` |

Install:
```bash
pip install pandas plotly streamlit openpyxl
```

---

## Input Data Schemas

### Portfolio DataFrame (`portdf` / `merged_df`)

| Column      | Type         | Notes                         |
|-------------|--------------|-------------------------------|
| `TradeDate` | datetime64   | After rename from `Trade Date`|
| `TradeType` | str          | `"buy"` or `"sell"`           |
| `Symbol`    | str          | Uppercase ticker              |
| `Quantity`  | int / float  | Number of shares              |
| `Price`     | float        | Price per share               |
| `Industry`  | str          | Sector/industry classification |

### NIFTY DataFrame (`nifty_df`)

| Column  | Type   | Notes                         |
|---------|--------|-------------------------------|
| `Date`  | str    | Format `"dd-mm-YYYY"`         |
| `Close` | float  | Daily closing price           |
| `52wkH` | float  | 52-week high                  |
| `52wkL` | float  | 52-week low                   |
