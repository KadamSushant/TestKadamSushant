# File Analysis.ipynb - Function Documentation

Complete function reference for the File Analysis notebook. Use this for understanding logic, refactoring, or generating new code.

---

## 1. Data Loading Functions


### 1.1 `load_dividends(csv_path: str) -> pd.DataFrame`

**Purpose:** Load dividend data from CSV file with file existence validation.

**Parameters:**
- `csv_path` (str): Path to dividend CSV file (e.g., "Dividend-data.csv")

**Returns:**
- `pd.DataFrame`: Dividend data with columns Symbol, Event Date (or Ex Date/Final Date), Dividend

**Logic:**
1. Convert path string to Path object
2. Check if file exists using `.exists()`
3. If exists → read CSV and return
4. If not → raise FileNotFoundError with descriptive message

**Example Usage:**
```python
div_raw = load_dividends("Dividend-data.csv")
```

**Dependencies:** `pandas`, `pathlib.Path`

**Raises:** `FileNotFoundError` with context: "Dividend file not found: {csv_path}"

---

### 1.2 `load_sector(csv_path: str) -> pd.DataFrame`

**Purpose:** Load sector/industry mapping data from CSV file.

**Parameters:**
- `csv_path` (str): Path to sector mapping CSV (e.g., "clean_z_trans_sector.csv")

**Returns:**
- `pd.DataFrame`: Sector mapping with columns: Symbol, Sector, Industry

**Logic:**
1. Convert path string to Path object
2. Check file existence using `.exists()`
3. If exists → read CSV and return
4. If not → raise FileNotFoundError

**Example Usage:**
```python
sect_raw = load_sector("clean_z_trans_sector.csv")
```

**Dependencies:** `pandas`, `pathlib.Path`

**Raises:** `FileNotFoundError` with message: "Sector file not found: {csv_path}"

**Expected Columns:** 
- Symbol (uppercase, no suffix like -E/-EQ)
- Sector (e.g., "Energy", "IT")
- Industry (e.g., "Oil & Gas", "Software")

---



### 1.2 `load_nifty(csv_path: str) -> pd.DataFrame`

**Purpose:** Load nifty mapping data from CSV file.

**Parameters:**
- `csv_path` (str): Path to sector mapping CSV (e.g., ".csv")

**Returns:**
- `pd.DataFrame`: Sector mapping with columns: Date, Open, High , Low, Close , Volume 

**Logic:**
1. Convert path string to Path object
2. Check file existence using `.exists()`
3. If exists → read CSV and return
4. If not → raise FileNotFoundError

**Example Usage:**
```python
sect_raw = load_sector("nifty.csv")
```

**Dependencies:** `pandas`, `pathlib.Path`

**Raises:** `FileNotFoundError` with message: "Sector file not found: {csv_path}"

**Expected Columns:** 
- Symbol (uppercase, no suffix like -E/-EQ)
- Sector (e.g., "Energy", "IT")
- Industry (e.g., "Oil & Gas", "Software")

---


## 2. Data Cleaning Functions

---

### 2.2 `clean_dividends(df: pd.DataFrame) -> pd.DataFrame`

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
   - Set `date_col = 'Ex Date'` if `USE_EX_DATE == True`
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

## 3. Dynamic Header Detection Function

### 3.1 `load_with_dynamic_header(path, sheet_name=SHEET_NAME, search_rows=200) -> pd.DataFrame`

**Purpose:** Load Excel files with unknown header row position by detecting "ISIN" column.

**Parameters:**
- `path` (str): Path to Excel file
- `sheet_name` (int or str, default=0): Sheet name or index
- `search_rows` (int, default=200): Maximum rows to scan for header detection

**Returns:**
- `pd.DataFrame`: Data with correctly identified header row

**Logic:**

1. **Sample Read:**
   - Read first `search_rows` rows WITHOUT a header row (`header=None`)
   - Use openpyxl engine

2. **Detect Header Row:**
   - Iterate through sampled rows
   - Search for row containing cell value matching "isin" (case-insensitive, stripped)
   - Store index of first matching row as `header_row_idx`

3. **Re-read with Detected Header:**
   - Read Excel again using detected row index as header
   - Apply openpyxl engine

4. **Normalize Columns:**
   - Strip whitespace from all column names
   - Ensures clean access to columns

5. **Validate and Clean:**
   - Drop completely empty rows (`dropna(how="all")`)
   - Check that "ISIN" column exists after parsing
   - Drop rows where ISIN is NaN

**Example Usage:**
```python
df = load_with_dynamic_header("Neo-2023-2024.xlsx")
# Automatically finds ISIN row and uses it as header
```

**Dependencies:** `pandas`, openpyxl engine

**Raises:** 
- `ValueError` if "ISIN" header row not found in first `search_rows`
- `ValueError` if "ISIN" column not found after parsing

**Design Pattern:** Handles variable export formats from different brokers where preamble text precedes actual data

---

## 4. File Merging Functions

### 4.1 `merge_files(files: list) -> pd.DataFrame`

**Purpose:** Merge multiple transaction files (Excel/CSV from multiple brokers) into single DataFrame.

**Parameters:**
- `files` (list of str): List of file paths to merge (e.g., ["Neo-2023-2024.xlsx", "Neo-2024-2025.xlsx"])

**Returns:**
- `pd.DataFrame`: Merged data with standardized columns

**Logic:**

1. **Load Each File:**
   - For each file in list:
     - Check if file exists using `os.path.exists()`
     - If exists → load using `load_with_dynamic_header()`
     - If not exists → print warning and skip

2. **Validate Non-Empty:**
   - If all files missing/failed → raise SystemExit("No input files loaded.")

3. **Concatenate:**
   - Combine all loaded DataFrames using `pd.concat(frames, ignore_index=True)`
   - Reset index to continuous 0-based numbering

4. **Remove Duplicates:**
   - Define subset columns: Trade Date, ISIN, Transaction Type, Quantity, Total
   - Keep only columns that exist in merged data
   - Drop duplicate rows based on subset

5. **Reorder Columns:**
   - Move key columns to front (in order):
     - Trade Date, Trade Time, Order Time, Security Name, ISIN, Exchange
     - Order Source, Transaction Type, Product Type, Quantity, Market Rate
     - Total, GST, Brokerage, Misc., Total Charges, STT/CTT
   - Append remaining columns at end

6. **Standardize Trade Type:**
   - Transaction Type: `.lower()`, normalize 'b'→'buy', 's'→'sell'

**Example Usage:**
```python
merged_df = merge_files([
    "Neo-2023-2024.xlsx",
    "Neo-2024-2025.xlsx",
    "Neo-2025-2026.xlsx"
])
```

**Dependencies:** `pandas`, `os`, `load_with_dynamic_header()`

**Raises:** `SystemExit` if no valid files found

**Notes:**
- Handles missing files gracefully (warns and skips)
- Reorders columns for readability
- Removes duplicates automatically
- Returns all columns from all files (union, not intersection)

---

## 5. Corporate Action Functions

### 5.1 `extract_bonus_ratio(purpose_text: str) -> float or None`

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

### 5.2 `extract_split_ratio(purpose_text: str) -> float or None`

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

## 6. Portfolio Analysis Functions

### 6.1 `extract_years(portdf: pd.DataFrame) -> list`

**Purpose:** Extract unique financial years from portfolio Trade Date column.

**Parameters:**
- `portdf` (pd.DataFrame): Portfolio data with "Trade Date" column (datetime type)

**Returns:**
- `list` of int: Sorted unique years (e.g., [2022, 2023, 2024])

**Logic:**

1. **Extract Year Component:**
   - Access Trade Date column
   - Apply `.dt.year` accessor (datetime method)
   - Drop NaN values

2. **Get Unique Years:**
   - Apply `.unique()` to get distinct years

3. **Sort:**
   - Use `sorted()` to arrange chronologically

4. **Validate:**
   - If no years found → raise ValueError

**Example Usage:**
```python
years = extract_years(portdf)  # Returns [2022, 2023, 2024]
```

**Dependencies:** `pandas` with datetime column

**Raises:** `ValueError` if no valid years found (all Trade Dates are NaT)

**Notes:**
- Requires Trade Date to be datetime type (use `clean_portfolio()` first)
- Returns calendar years, not financial years
- Can be used to iterate yearly data processing

---

### 6.2 `apply_stock_adjustments(holdings: float, sb_records: pd.DataFrame) -> float`

**Purpose:** Apply cumulative stock split and bonus multipliers to share holding quantity.

**Parameters:**
- `holdings` (float): Original quantity of shares
- `sb_records` (pd.DataFrame): DataFrame with columns 'Bonus Multiplier' and 'Split Multiplier'

**Returns:**
- `float`: Adjusted quantity after all multipliers applied

**Logic:**

1. **Initialize:**
   - Set `adjusted_qty = holdings`

2. **Iterate Through Records:**
   - For each row in sb_records:
     - Get Bonus Multiplier (default 1 if missing)
     - Get Split Multiplier (default 1 if missing)
     - Multiply: `adjusted_qty *= bonus_mult * split_mult`

3. **Return Final Quantity:**
   - Result after all corporate actions applied

**Example Usage:**
```python
adjusted = apply_stock_adjustments(100, sb_records)
# If bonus 1.5x and split 5x: 100 * 1.5 * 5 = 750 shares
```

**Dependencies:** `pandas`

**Notes:**
- Handles NaN in multiplier columns (defaults to 1)
- Order of operations: bonus then split (order doesn't matter for multiplication)
- Can handle multiple corporate actions in same year

**Example with Multiple Actions:**
```python
holdings = 100
# 2022: Bonus 1:2 (mult 1.5)
# 2023: Split 1:5 (mult 5.0)
adjusted = apply_stock_adjustments(holdings, sb_records)
# Result: 100 * 1.5 * 5 = 750
```

---

### 6.3 `process_yearly_data(portdf: pd.DataFrame, sbdf: pd.DataFrame, years: list) -> pd.DataFrame`

**Purpose:** Calculate year-wise portfolio holdings with stock adjustments applied.

**Parameters:**
- `portdf` (pd.DataFrame): Portfolio transactions with Trade Date, Symbol, Quantity
- `sbdf` (pd.DataFrame): Stock adjustments (splits/bonuses) with EX-DATE, SYMBOL columns
- `years` (list): List of years to process (from `extract_years()`)

**Returns:**
- `pd.DataFrame`: Results with columns:
  - Year (int)
  - Symbol (str)
  - Original Holdings (int) - before adjustments
  - Adjusted Holdings (float) - after adjustments

**Logic:**

1. **Initialize Results List:**
   - Empty list to accumulate records

2. **For Each Year:**
   - Filter portfolio to trades in that year
   - Get unique symbols from that year's trades

3. **For Each Symbol in Year:**
   - Get relevant corporate actions: sb_records where SYMBOL matches and EX-DATE year matches
   - Calculate holdings: sum of Quantity for all trades of that symbol in the year
   - If corporate actions exist:
     - Call `apply_stock_adjustments(holdings, sb_records)`
     - Append result record with original and adjusted quantities
   - If no corporate actions:
     - Adjusted = Original (no adjustment needed)

4. **Assemble Output:**
   - Convert results list to DataFrame

**Example Usage:**
```python
result_df = process_yearly_data(portdf, sbdf, [2022, 2023, 2024])
# Output:
#   Year  Symbol  Original Holdings  Adjusted Holdings
# 0 2022  RELIANCE      100              150.0  (bonus 1.5x applied)
# 1 2022  TCS           50               50.0   (no adjustment)
# 2 2023  RELIANCE      75               375.0  (split 5x applied)
```

**Dependencies:** `pandas`, `extract_years()`, `apply_stock_adjustments()`

**Notes:**
- Only includes symbols with corporate actions (if modifications desired)
- Can be modified to include all symbols even without adjustments
- EX-DATE must be datetime type in sbdf

**Alternative Purpose:**
Used in context of "Calculate adjusted holdings at year-end considering stock splits/bonuses that occurred during the year"

---

### 6.4 `process_yearly_data(year: int, sbdf: pd.DataFrame, portdf: pd.DataFrame) -> dict`

**Purpose:** Calculate holdings at each dividend/corporate action date for a single year.

**Parameters:**
- `year` (int): Financial year to process (e.g., 2022)
- `sbdf` (pd.DataFrame): Stock adjustments with EX-DATE, SYMBOL, columns
- `portdf` (pd.DataFrame): Portfolio with Symbol, Trade Date, Quantity

**Returns:**
- `dict`: Mapping {symbol: {'EX-DATE': date, 'Total Holding Before EX-DATE': qty}}

**Logic:**

1. **Filter Corporate Actions:**
   - Get sbdf records where EX-DATE year equals input year

2. **For Each Corporate Action:**
   - Extract: symbol, ex_date
   - Filter portfolio: trades of this symbol BEFORE ex_date
   - Calculate: sum of Quantity (holdings before event)
   - Store in dict: `total_holdings[symbol] = {'EX-DATE': ex_date, 'Total Holding Before EX-DATE': qty}`

3. **Return Dictionary:**
   - Key: symbol
   - Value: dict with ex_date and quantity at event

**Example Usage:**
```python
result_2022 = process_yearly_data(2022, sbdf, portdf)
# Output:
# {
#   'RELIANCE': {'EX-DATE': datetime(2022, 2, 15), 'Total Holding Before EX-DATE': 100},
#   'TCS': {'EX-DATE': datetime(2022, 3, 10), 'Total Holding Before EX-DATE': 50}
# }
```

**Dependencies:** `pandas`

**Notes:**
- Uses `pd.merge_asof()` logic implicitly (trades before ex_date)
- Tracks holdings at point-in-time of corporate action
- Useful for dividend calculation (holdings at dividend record date)

**Difference from 6.3:**
- 6.3: Year-end holdings with adjustments applied
- 6.4: Holding at each event date (no adjustments, point-in-time)

---

## 7. Data Transformation Helper Functions

### 7.1 `to_datetime_excel(series: pd.Series) -> pd.Series`

**Purpose:** Convert Excel serial numbers or string dates to pandas datetime.

**Parameters:**
- `series` (pd.Series): Series with mixed date formats (numeric or string)

**Returns:**
- `pd.Series`: All values converted to datetime64 type

**Logic:**
1. Try numeric conversion: `pd.to_numeric()` then check for Excel serial format
2. Fallback to string date parsing: `pd.to_datetime(errors='coerce')`
3. Handle both DD-MM-YYYY and MM-DD-YYYY formats

**Implementation Note:** Not explicitly shown in notebook but referenced in docstring context

---

### 7.2 `fiscal_year_label(dt: datetime) -> str`

**Purpose:** Convert calendar date to Indian financial year label.

**Parameters:**
- `dt` (datetime): Date object

**Returns:**
- `str`: FY label like "FY2024-25"

**Logic:**
- If month >= 4: FY starts in current year → "FY{year}-{year+1%100}"
- If month < 4: FY started in previous year → "FY{year-1}-{year%100}"

**Example:**
- March 15, 2024 → "FY2023-24"
- April 1, 2024 → "FY2024-25"

**Implementation Note:** Conceptually used but not explicitly defined in notebook

---

## 8. Configuration Variables

Located in **Cell 2** of notebook:

```python
PORTFOLIO_BASENAME = 'tradebook-ZBH717-EQ 9'
DIVIDEND_FILE = 'Dividend-data.csv'
SECTOR_FILE = 'clean_z_trans_sector.csv'

FISCAL_YEAR_START_MONTH = 4        # 4 => Indian FY; 1 for calendar year
INCLUDE_PREV_HOLDINGS = True       # Include prev-year holdings in qty calculation
USE_EX_DATE = True                # Use 'Ex Date' vs 'Final Date' for dividends
OUTPUT_DIR = Path('.')

INPUT_FILES = [
    "Neo-2023-2024.xlsx",
    "Neo-2024-2025.xlsx",
    "Neo-2025-2026.xlsx",
]

SHEET_NAME = 0    # First sheet index
```

**Usage in Functions:**
- `FISCAL_YEAR_START_MONTH`: For FY calculation logic
- `USE_EX_DATE`: Used in `clean_dividends()`
- `INPUT_FILES`: Used in `merge_files()`
- `SHEET_NAME`: Used in `load_with_dynamic_header()`

---

## 9. Function Call Dependency Map

```
Main Workflow:
│
├─ try_load_portfolio("tradebook-ZBH717-EQ 9") → port_raw
│  └─ clean_portfolio(port_raw) → portdf
│
├─ load_dividends("Dividend-data.csv") → div_raw
│  └─ clean_dividends(div_raw) → dividf
│
├─ load_sector("clean_z_trans_sector.csv") → sect_raw
│
└─ merge_files(INPUT_FILES) → merged_df
   └─ load_with_dynamic_header() [called internally]

Analysis Workflow:
│
├─ extract_years(portdf) → years
│
└─ process_yearly_data(portdf, sbdf, years) → result_df
   └─ apply_stock_adjustments() [called internally]

Corporate Actions:
│
├─ extract_bonus_ratio(purpose_text) → float
│
└─ extract_split_ratio(purpose_text) → float
```

---

## 10. Data Type Summary

### Input Data Types:
| Variable | Type | Source | Key Columns |
|----------|------|--------|------------|
| `port_raw` | DataFrame | try_load_portfolio() | Trade Date, Symbol, ISIN, Trade Type, Quantity, Price |
| `div_raw` | DataFrame | load_dividends() | Symbol, Ex Date/Final Date, Dividend |
| `sect_raw` | DataFrame | load_sector() | Symbol, Sector, Industry |
| `merged_df` | DataFrame | merge_files() | Trade Date, ISIN, Transaction Type, Quantity, Total |

### Output Data Types:
| Variable | Type | Source | Key Columns |
|----------|------|--------|------------|
| `portdf` | DataFrame | clean_portfolio() | Trade Date (datetime), Symbol (str), Trade Type (str), Quantity (int), Price (float) |
| `dividf` | DataFrame | clean_dividends() | Symbol (str), Event Date (datetime), Dividend (float) |
| `result_df` | DataFrame | process_yearly_data() | Year (int), Symbol (str), Original Holdings (int), Adjusted Holdings (float) |
| `isin_to_symbol` | Series | Mapping creation | Index: ISIN, Values: Symbol |

---

## 11. Error Handling Summary

| Function | Error Type | Condition | Message |
|----------|-----------|-----------|---------|
| `try_load_portfolio()` | FileNotFoundError | Neither CSV nor XLSX exist | "Neither 'Portfolio-Data.csv' nor 'Portfolio-Data.xlsx' found." |
| `load_dividends()` | FileNotFoundError | File not found | f"Dividend file not found: {csv_path}" |
| `load_sector()` | FileNotFoundError | File not found | f"Sector file not found: {csv_path}" |
| `clean_portfolio()` | ValueError | Missing required columns | f"Portfolio data missing required columns: {missing}" |
| `clean_dividends()` | ValueError | Missing required columns | f"Dividend data missing required columns: {missing}" |
| `load_with_dynamic_header()` | ValueError | ISIN row not found | f"Could not find a header row with 'ISIN' in {path}" |
| `load_with_dynamic_header()` | ValueError | ISIN column not found | f"Column 'ISIN' not found after parsing {path}" |
| `merge_files()` | SystemExit | No input files valid | "No input files loaded." |
| `extract_years()` | ValueError | No valid years found | "No valid years found in portfolio data." |

---

## 12. Key Algorithms & Patterns

### Pattern 1: File Loading with Fallback
```python
# Try primary path, fall back to alternative
if Path(file1).exists():
    return read(file1)
elif Path(file2).exists():
    return read(file2)
else:
    raise FileNotFoundError()
```

### Pattern 2: Dynamic Header Detection
```python
# Read sample, find row with key column, re-read with that header
sample = read_without_header(search_rows=200)
header_idx = find_row_with("ISIN")
return read_with_header(header_idx)
```

### Pattern 3: Data Cleaning Pipeline
```python
# Normalize → Validate → Extract → Type Convert → Filter NaN
df.columns = normalize(df.columns)
check_required_columns()
df = df[required_cols]
convert_types()
df = df.dropna(subset=critical_cols)
```

### Pattern 4: Regex Extraction with Fallback
```python
match = regex_search(pattern, text)
if match:
    return calculate(match.groups())
else:
    return None  # Graceful degradation
```

### Pattern 5: Point-in-Time Aggregation
```python
# For each event, sum holdings as-of that date
for event_date in events:
    holdings = sum(trades where trade_date < event_date)
    store(event_date, holdings)
```

---

## 13. Testing & Validation Checklist

- [ ] `try_load_portfolio()`: Verify CSV and XLSX formats both work
- [ ] `load_dividends()`: Check error message when file missing
- [ ] `clean_portfolio()`: Test with preamble rows, mixed formats
- [ ] `clean_dividends()`: Verify both "Ex Date" and "Final Date" columns handled
- [ ] `load_with_dynamic_header()`: Test with header at different rows
- [ ] `merge_files()`: Test skip behavior for missing files
- [ ] `extract_bonus_ratio()`: Test various bonus text formats
- [ ] `extract_split_ratio()`: Test various split text formats
- [ ] `process_yearly_data()`: Verify holdings calculation before/after adjustments
- [ ] All functions handle NaN/None gracefully

---

**Last Updated:** May 30, 2026  
**Document Purpose:** Function reference for code generation and refactoring with Claude  
**Total Functions Documented:** 13

