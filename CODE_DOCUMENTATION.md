# FinancialSummary.py - Code Documentation

## Overview
A **Streamlit-based financial dashboard** for analyzing personal investment portfolio with focus on:
- Trading behavior analysis
- 52-week high/low trading patterns
- Dividend tracking and calculations
- Monthly/yearly trends by sector/industry
- Smart vs. emotional trading indicators

---

## Architecture & Data Flow

```
User uploads portfolio CSV
    ↓
clean_portfolio() → standardized trades
    ↓
merge with sector/industry mappings
    ↓
Multiple analysis functions:
  ├─ mapgraph() → visualization engine
  ├─ calporttran() → dividend calculations
  ├─ buy_sell_52week_trend() → behavior patterns
  └─ buy_sell_52week_analytics() → momentum analysis
    ↓
Display via Streamlit (charts, tables, metrics)
```

---

## Key Data Structures

### 1. **Portfolio DataFrame (portdf)**
After `clean_portfolio()`:
```
Columns: Trade Date, Symbol, ISIN, Trade Type, Quantity, Price
         (Plus added: Industry, Sector from merge)
Types:   datetime, str, str, {'buy','sell'}, int, float
```

### 2. **Transaction Value DataFrame (tranval)**
Generated from daily aggregation:
```
Columns: TradeDate, Buy Value, Sell Value, net, Close, 52wkH, 52wkL
         Behaviour, Momentum_Score, Near_52W_High, Near_52W_Low, etc.
```

### 3. **Monthly Summary (monthly_summary)**
Grouped by Month and Industry:
```
Index: (Month_Group, Industry)
Columns: Total Trades, Buy Quantity, Buy Value, Sell Quantity, Sell Value
```

---

## Main Functions Reference

### Data Cleaning & Preparation

#### `clean_portfolio(df: pd.DataFrame) -> pd.DataFrame`
**Purpose:** Standardize raw portfolio export data
- Handles files with preamble rows (non-data header junk)
- Looks for row containing 'Symbol', 'Trade Date', 'ISIN'
- Standardizes:
  - Symbol: strip, uppercase, remove suffixes (-EQ, -E, -BE)
  - Trade Type: normalize to 'buy'/'sell'
  - Quantity: convert to int, drop NaN
  - Date: parse to datetime, drop invalid

**Issues:**
- Currently imports from hardcoded 'Portfolio-Data.xlsx' on recovery
- Should parameterize file path
- Error handling could be more verbose

---

#### `clean_dividends(df: pd.DataFrame) -> pd.DataFrame`
**Purpose:** Standardize dividend data (from Excel)
- Filters columns: Symbol, Event Date (or Ex Date), Dividend
- Normalizes symbol names
- Converts dates and dividend amounts to numeric

**Note:** Uses global `USE_EX_DATE` (not defined in file)

---

#### `to_datetime_excel(series: pd.Series) -> pd.Series`
**Purpose:** Handle Excel serial date format (numbers) and text dates
- If numeric: convert from Excel epoch (1899-12-30)
- If text: parse as datetime string

---

### Dividend Calculations

#### `calporttran(cpfdf, cdiv_filtered)`
**Purpose:** Calculate dividend income per FY and holdings at FY-end
**Input:** Portfolio trades + filtered dividends
**Output:** Displays 3 tables (current FY, previous FY, total summary)

**Key Steps:**
1. Create signed quantities (buy=+, sell=-)
2. Calculate cumulative holdings per symbol (CumQty)
3. For each dividend event:
   - Look back to find holdings at that date (merge_asof backward)
   - Calculate: Dividend_Amount = Holdings × Dividend per share
4. Aggregate by FY and symbol
5. Calculate holdings at FY-end (March 31)
6. Split into current vs. previous FY tables

**Data Issues to Watch:**
- `merge_asof()` requires sorted data
- Holdings = 0 if no trades before dividend date
- FY is calculated based on EventDate (April cutoff)

---

### Trading Behavior Analysis

#### `buy_sell_52week_trend(portdf, nifty_df, threshold_pct)`
**Purpose:** Identify smart vs. emotional trading patterns
**Logic:**
- Aggregate daily net buy/sell values
- Merge with NIFTY 52-week high/low prices
- Flag when net buying occurs NEAR 52W high (emotional = bad)
- Flag when net selling occurs NEAR 52W low (emotional = bad)

**Behavior Classification:**
```
"Buy near 52W High"   → Emotional (buying fear/FOMO)
"Buy near 52W Low"    → Smart (buying dips)
"Sell near 52W Low"   → Emotional (panic selling)
"Sell near 52W High"  → Smart (taking profits)
"Neutral"             → No clear pattern
```

**Threshold Logic:**
- "Near 52W High" = (52wkH - Close) / 52wkH ≤ threshold_pct (default 5%)
- "Near 52W Low" = (Close - 52wkL) / 52wkL ≤ threshold_pct

**Issues:**
- Hardcoded threshold (5%) - should be parameterized
- NIFTY data may have missing dates → NaN merges
- Doesn't account for sector-specific movements

---

#### `buy_sell_52week_analytics(portdf, nifty_df, windows=5, thresholds=[0.01, 0.02, 0.03])`
**Purpose:** Multi-window momentum analysis + sensitivity testing
**Outputs:**
1. **Net Buy vs Index Close** chart (dual axis)
2. **Momentum Score** (rolling average of net buy)
3. **Distribution histogram** (buy intensity vs sell intensity)
4. **Sensitivity table** (count of smart actions at different thresholds)

**Key Features:**
- Rolling momentum (default 5-day window)
- Tests multiple threshold sensitivities
- Good for detecting when smart trading accelerates

---

### Visualization Functions

#### `mapgraph(merged_df)`
**Purpose:** Main visualization orchestrator
**Steps:**
1. Parse dates, extract month/year/FY
2. Separate buy vs sell trades
3. Aggregate monthly and by industry
4. Route to `renederchart()` based on user selection

**User Options:**
- Financial Year trend
- Monthly trend
- Industry-wise breakdown
- FY with Industry detail

---

#### `renederchart(monthly_trend, industry_summary, trend_type, unique_years, monthly_summary)`
**Purpose:** Render appropriate chart based on trend_type
**Chart Types:**
1. **Financial Year**: Horizontal bars, grouped by FY (buy vs sell)
2. **Monthly**: Horizontal bars, one per month
3. **Industry Wise**: Horizontal bars, one per industry
4. **FY With Industry**: Multiple charts, one per FY, showing industry breakdown

**Formatting:**
- Values labeled in ₹K (thousands) or ₹L (lakhs/hundred thousands)
- Uses `format_labels()` for currency formatting
- Bar colors: blue (buy), red (sell)

---

#### `rendersunb(merged_df)`
**Purpose:** Interactive hierarchy visualization
- Creates sunburst chart: Year → Month → Industry → Symbol
- Sized by trade value
- Useful for drill-down analysis

---

#### `plot_behaviour_scatter(tranval)`
**Purpose:** Plot trading behavior vs 52-week zones
**Markers:**
- Green triangle-up: Buy near 52W Low (smart)
- Dark green circle: Buy near 52W Low
- Orange triangle-down: Sell near 52W High
- Red X: Sell near 52W Low (panic)

---

### Helper Functions

#### `format_labels(values)`
Converts numeric values to human-readable format:
- < ₹1L: "₹XK" (thousands)
- ≥ ₹1L: "₹X.XL" (lakhs)

---

#### `fiscal_year_label(dt: pd.Timestamp) -> str`
**Purpose:** Convert date to Indian financial year label
- If month ≥ April: FY starts in current year
- Otherwise: FY started in previous year
- Example: `2024-06-15` → `FY2024-25`

---

#### `fiscal_year_end_dt(fy_label: str) -> pd.Timestamp`
**Purpose:** Convert FY label back to March 31 of end year
- Input: "FY2024-25"
- Output: `2025-03-31`

---

## Data File Requirements

### Input Files (hardcoded paths)
1. **Portfolio upload** (user-provided CSV)
   - Required columns: Trade Date, Symbol, ISIN, Trade Type, Quantity, Price
   - May have preamble rows before header

2. **Clean-Dividend.xlsx**
   - Columns: Symbol, EventDate (or Ex Date), Dividend
   - Parsed with openpyxl

3. **clean_z_trans_sector.csv** (sector/industry mapping)
   - Columns: Symbol, Industry, Sector
   - Used to enrich portfolio data

4. **nifty-updated.csv** (NIFTY reference data)
   - Columns: Date (DD-MM-YYYY format), Close, 52wkH, 52wkL

---

## Current Issues & Limitations

### 🔴 Critical Issues

1. **Hardcoded File Paths**
   - `SECTOR_FILE = 'clean_z_trans_sector.csv'` (relative path)
   - Excel imports hardcoded filename
   - Should use `st.file_uploader()` or config

2. **Undefined Global Variable**
   - `USE_EX_DATE` used in `clean_dividends()` but never defined
   - Will cause NameError if executed

3. **Missing Data Handling**
   - NIFTY merges may create many NaN values if dates don't match
   - No validation that required columns exist in uploaded file
   - Silent NaN propagation in calculations

4. **Duplicate Code**
   - `buy_sell_52week_trend()` and `buy_sell_52week_analytics()` repeat same aggregation logic
   - Daily net calculation duplicated 2x

5. **Unused Functions**
   - `rolling_smart_panic()` called but never defined
   - `classify_trading_psychology()` defined but unused
   - `signal_score_by_period()` defined but unused

### 🟡 Design Issues

1. **Function Signature Overload**
   - `renederchart()` has 5 parameters, high cognitive load
   - Could be split by chart type

2. **State Management**
   - Heavy reliance on `@st.cache_data` not visible (should add for performance)
   - File loading done inline instead of separate function

3. **Error Messages**
   - Generic error handling, hard to debug
   - No logging or debugging output

4. **Testing**
   - No unit tests
   - Manual testing only

### 🟠 Performance Issues

1. **Merge Operations**
   - Multiple `groupby().apply()` with lambda (slow)
   - Should use `.agg()` dict syntax

2. **Repeated Calculations**
   - NIFTY data loaded fresh each time (not cached)
   - Date conversions redone in multiple functions

---

## Recommended Refactoring Priorities

### Priority 1 (Critical)
1. Move file paths to Streamlit `st.file_uploader()` or config
2. Define `USE_EX_DATE` constant
3. Add data validation after each load
4. Consolidate duplicate aggregation logic

### Priority 2 (High)
1. Cache expensive operations with `@st.cache_data`
2. Extract aggregation patterns into reusable functions
3. Add error handling with user-friendly messages
4. Split large functions by responsibility

### Priority 3 (Nice-to-have)
1. Add logging for debugging
2. Create unit tests for helpers
3. Add progress indicators for long operations
4. Implement retry logic for file loads

---

## Rewriting Guide for Claude

### For Full Rewrite:
1. **Phase 1**: Extract aggregation logic into pipeline functions
2. **Phase 2**: Refactor visualization layer (use factory pattern for charts)
3. **Phase 3**: Add configuration layer (file paths, thresholds)
4. **Phase 4**: Add error handling & validation throughout
5. **Phase 5**: Add caching and performance optimizations

### For Incremental Fixes:
1. Start with `clean_portfolio()` (most fragile)
2. Move to dividend calculations
3. Then refactor duplicated aggregations
4. Finally, improve visualization functions

---

## Example Data Flows

### Flow 1: Portfolio Upload → Analysis
```python
upload → clean_portfolio() → merge with sectors → mapgraph() → renders 4 chart types
```

### Flow 2: Dividend Calculation
```python
cdiv_filtered (date + symbol validated)
    ↓
For each symbol:
  Find trades before dividend date (merge_asof backward)
    ↓
  Calculate holdings at dividend date
    ↓
  Multiply by dividend per share
    ↓
Aggregate by FY → Display 3 tables
```

### Flow 3: Trading Behavior
```python
portfolio trades
    ↓
Daily aggregation: buy value + sell value → net
    ↓
Merge with NIFTY 52-week data
    ↓
Classification:
  ├─ If net > 0 & near 52W high → "Buy near High" (emotional)
  ├─ If net > 0 & near 52W low → "Buy near Low" (smart)
  ├─ If net < 0 & near 52W high → "Sell near High" (smart)
  └─ If net < 0 & near 52W low → "Sell near Low" (emotional)
    ↓
Plot with color/symbol coding
```

---

## Testing Checklist

- [ ] Portfolio with preamble rows parses correctly
- [ ] Symbol normalization handles all suffixes (-EQ, -E, -BE, etc.)
- [ ] Dividend dates before first trade don't cause errors
- [ ] NIFTY dates missing from portfolio don't break merge
- [ ] FY calculations correct (April 1 cutoff)
- [ ] Holdings negative after sells handled correctly
- [ ] Threshold sensitivity accurate (5% formula)
- [ ] Currency formatting correct for all ranges (₹K, ₹L)
- [ ] Sunburst chart renders without errors

---

## Dependencies
- `streamlit`: UI framework
- `pandas`: Data manipulation
- `numpy`: Numeric operations
- `plotly.express`, `plotly.graph_objects`: Charting
- `openpyxl`: Excel reading (via `pd.read_excel`)

---

## Quick Reference: Column Names in Each Stage

| Stage | Columns |
|-------|---------|
| Raw upload | Trade Date, Symbol, ISIN, Trade Type, Quantity, Price |
| After clean | Same + uppercase Symbol, normalized TradeType |
| After merge | Same + Industry, Sector |
| Daily agg | TradeDate, Buy Value, Sell Value, net |
| With NIFTY | Same + Close, 52wkH, 52wkL |
| Classified | Same + Behaviour, Near_52W_High, Near_52W_Low |
