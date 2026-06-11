# - Function Documentation for file cleanup 

Complete function reference for the File Analysis notebook. Use this for understanding logic, refactoring, or generating new code.

---

## 1. Data Cleaning Functions

### 1.1 `clean_portfolio(df: pd.DataFrame) -> pd.DataFrame`

**Purpose:** Standardize and validate portfolio transaction data.

**Parameters:**
- `df` (pd.DataFrame): Raw portfolio data (may have preamble rows, mixed formats)

**Returns:**
- `pd.DataFrame`: Cleaned portfolio with columns: Trade Date, Symbol, ISIN, Trade Type, Quantity, Price
- All columns properly typed (datetime, string, int, float)

**Logic:**

1. **Find Header Row:**
   - Iterate through first 200 rows
   - Search for row containing "Symbol" OR "ISIN" OR "Security Name"
   - Mark that row as header start point

2. **Extract Required Columns:**
   - Slice DataFrame from header row onward
   - Set marked row as column names
   - Drop the header row from data
   - Drop empty columns

3. **Validate Columns:**
   - Check for required columns: Trade Date, Symbol, ISIN, Trade Type, Quantity, Price
   - If missing → raise ValueError listing missing columns

4. **Standardize Data Types:**
   - Symbol: `.upper()` and `.strip()` spaces
   - Trade Type: `.lower()`, normalize 'b'→'buy', 's'→'sell'
   - Quantity: Convert to numeric, then to int
   - Price: Convert to numeric (float)
   - Trade Date: Convert to datetime (handles mixed formats)

5. **Drop Incomplete Rows:**
   - Remove rows with NaN in: Trade Date, Symbol, Trade Type, Quantity

**Example Usage:**
```python
portdf = clean_portfolio(port_raw)
# Result has standardized types and no preamble rows
```

**Key Transformations:**
```python
df['Symbol'] = df['Symbol'].astype(str).str.strip().str.upper()
df['Trade Type'] = df['Trade Type'].astype(str).str.strip().str.lower().replace({'b':'buy','s':'sell'})
df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce').astype(int)
df['Trade Date'] = pd.to_datetime(df['Trade Date'], errors='coerce')
```

**Dependencies:** `pandas`

**Raises:** `ValueError` if required columns missing after cleaning

**Notes:**
- Handles broker export formats with multiple preamble rows
- Flexible column detection (case-insensitive)
- Automatic NaN handling in conversions

---

### 1.2 `clean_dividends(df: pd.DataFrame) -> pd.DataFrame`

**Purpose:** Standardize dividend data and convert to unified format.

**Parameters:**
- `df` (pd.DataFrame): Raw dividend data (may have inconsistent column names, mixed date formats)

**Returns:**
- `pd.DataFrame`: Cleaned dividend with columns: Symbol, Event Date, Dividend
- All rows complete (no NaN)

**Configuration Dependency:**
- Uses global `USE_EX_DATE` boolean:
  - If `True` → uses "Ex Date" column
  - If `False` → uses "Final Date" column

**Logic:**

1. **Normalize Column Names:**
   - Strip whitespace and remove tabs from column names
   - Makes names case-sensitive-safe for matching

2. **Determine Date Column:**
   - Set `date_col = 'Ex-Date'` if `USE_EX_DATE == True`
   - Set `date_col = 'Final Date'` if `USE_EX_DATE == False`

3. **Validate Required Columns:**
   - Check for: Symbol, {date_col}, Dividend
   - If missing → raise ValueError

4. **Extract and Rename:**
   - Select only required columns
   - Rename {date_col} → "Event Date"

5. **Standardize Data Types:**
   - Symbol: `.upper()` and `.strip()`
   - Event Date: Convert to datetime (handles mixed formats like "DD-MM-YYYY", Excel serial)
   - Dividend: Convert to numeric and round to 2 decimals

6. **Drop Incomplete Rows:**
   - Remove rows with NaN in Symbol, Event Date, or Dividend


**Example Usage:**
```python
dividf = clean_dividends(div_raw)
# Result: Symbol, Event Date, Dividend - all clean and complete
```

**Key Configuration:**
```python
USE_EX_DATE = True  # Toggle in config
date_col = 'Ex Date' if USE_EX_DATE else 'Final Date'
```

**Dependencies:** `pandas`, global `USE_EX_DATE`

**Raises:** `ValueError` if required columns missing

**Expected Input Columns:**
- One of: "Ex Date" OR "Final Date"
- Both should exist in raw data; cleaned version uses one based on config

---




## 2. Corporate Action Functions

### 2.1 `extract_bonus_ratio(purpose_text: str) -> float or None`

**Purpose:** Extract bonus multiplier from corporate action description text.

**Parameters:**
- `purpose_text` (str): Text like "Bonus 1:2" or "Bonus 2:3"

**Returns:**
- `float`: Multiplier for share adjustment (e.g., 1.5 for "Bonus 1:2")
- `None`: If no bonus pattern found or parse error

**Logic:**

1. **Regex Pattern Matching:**
   - Pattern: `r'Bonus\s*(\d{1,3}+)\s*:\s*(\d{1,3}+)'`
   - Searches for "Bonus" followed by two numbers with colon
   - Case-insensitive search

2. **Calculate Multiplier:**
   - Extract: bonus_before, bonus_after
   - Formula: `multiplier = (bonus_before + bonus_after) / bonus_after`
   - Example: "Bonus 1:2" → (1+2)/2 = 1.5

3. **Error Handling:**
   - Wrapped in try-except
   - Returns None on any exception

**Example Usage:**
```python
mult = extract_bonus_ratio("Bonus 1:2")  # Returns 1.5
mult = extract_bonus_ratio("Bonus 2:1")  # Returns 3.0
mult = extract_bonus_ratio("No bonus")   # Returns None
```

**Dependencies:** `re` (regex)

**Formula Explanation:**
- "Bonus 1:2" means for every 2 shares owned, you get 1 additional share
- Total: 2 (original) + 1 (bonus) = 3, so multiplier = 3/2 = 1.5
- Holding of 100 shares becomes 150 shares

---

### 2.2 `extract_split_ratio(purpose_text: str) -> float or None`

**Purpose:** Extract stock split multiplier from corporate action description.

**Parameters:**
- `purpose_text` (str): Text like "From Rs 10/- Per Share To Rs 2/- Per Share"

**Returns:**
- `float`: Multiplier for share adjustment (e.g., 5.0 for 1:5 split)
- `None`: If no split pattern found or parse error

**Logic:**

1. **Regex Pattern Matching:**
   - Pattern: `r'From\s*(?:Rs|Re)\s*(\d{1,3}(?:\.\d+)?)\s*(?:/-)?\s*(?:Per\s*Share)?\s*.*?To\s*(?:Rs|Re)\s*(\d{1,3}(?:\.\d+)?)'`
   - Flexible matching for various formats:
     - "From Rs 10/- Per Share To Rs 2/-"
     - "From Rs 10 To Rs 2"
     - "From Rs10 Per Share To Rs2 Per Share"
   - Case-insensitive

2. **Extract Prices:**
   - original_price (from group 1)
   - new_price (from group 2)

3. **Calculate Split Factor:**
   - Formula: `split_factor = original_price / new_price`
   - Example: "From 10 To 2" → 10/2 = 5

4. **Error Handling:**
   - Wrapped in try-except
   - Returns None on any exception

**Example Usage:**
```python
mult = extract_split_ratio("From Rs 10/- Per Share To Rs 2/- Per Share")  # Returns 5.0
mult = extract_split_ratio("From Rs 100 To Rs 10")  # Returns 10.0
mult = extract_split_ratio("No split")  # Returns None
```

**Dependencies:** `re` (regex)

**Formula Explanation:**
- "From Rs 10 To Rs 2" means 1:5 stock split (each share splits into 5)
- Holding of 100 shares (at Rs 10) becomes 500 shares (at Rs 2)
- Price adjustment: 10 → 2 (5x multiplier on quantity)

**Regex Handles:**
- Optional `/–` suffix (e.g., "Rs 10/-")
- Optional "Per Share" text
- Spaces around currency symbols
- Decimal prices (e.g., "Rs 10.50")
- Both "Rs" and "Re" prefixes

---



## 3. Overview
This script processes NIFTY market data to calculate 52-week highs/lows and daily trading metrics.

## 3.1 Code

```python
# Load CSV
df1 = pd.read_csv("niftynew2.csv")

# Convert Date to datetime
df1['Date'] = pd.to_datetime(df1['Date'], dayfirst=True)

# Sort by date (important for rolling)
df1 = df1.sort_values('Date')

# Define window for 52 weeks (approx. 252 trading days)
WINDOW = 252

# Calculate rolling 52 Week High & Low based on Close price
df1['52wkH'] = df1['Close'].rolling(window=WINDOW, min_periods=1).max()
df1['52wkL'] = df1['Close'].rolling(window=WINDOW, min_periods=1).min()

# --- New Columns ---

# Previous day Close
df1['PrevClose'] = df1['Close'].shift(1)

# DayR = 0 if today's close < previous close else 1
df1['DayR'] = (df1['Close'] >= df1['PrevClose']).astype(int)

# ToPoint = absolute difference between today close and previous close
df1['ToPoint'] = (df1['Close'] - df1['PrevClose']).abs().round(2)

# Drop helper column if not needed
df1.drop(columns=['PrevClose'], inplace=True)
```

## Variables Created

| Variable | Description |
|----------|-------------|
| `df1` | Main DataFrame loaded from CSV |
| `WINDOW` | Rolling window size (252 trading days ≈ 52 weeks) |
| `52wkH` | 52-week high (rolling maximum of Close price) |
| `52wkL` | 52-week low (rolling minimum of Close price) |
| `DayR` | Day Return indicator (1 if close ≥ prev close, else 0) |
| `ToPoint` | Absolute points moved from previous day |

## Steps

1. Load NIFTY market data from CSV
2. Convert Date column to datetime format
3. Sort by date for time-series operations
4. Calculate rolling 52-week highs and lows
5. Calculate daily return direction
6. Calculate absolute point movement
7. Clean up temporary columns