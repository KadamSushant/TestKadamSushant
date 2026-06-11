# - Function Documentation for file loading 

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
1. Convert path string to Path object. 
2. file are stored  data/raw/ folder 
3. Check if file exists using `.exists()`
4. If exists → read CSV and return
5. If not → raise FileNotFoundError with descriptive message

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
2. file are stored  data/raw/ folder 
3. Check file existence using `.exists()`
4. If exists → read CSV and return
5. If not → raise FileNotFoundError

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



### 1.3 `load_nifty(csv_path: str) -> pd.DataFrame`

**Purpose:** Load nifty mapping data from CSV file.

**Parameters:**
- `csv_path` (str): Path to sector mapping CSV (e.g., ".csv")

**Returns:**
- `pd.DataFrame`: Sector mapping with columns: Date, Open, High , Low, Close , Volume 

**Logic:**
1. Convert path string to Path object
2. file are stored  data/raw/ folder 
3. Check file existence using `.exists()`
4. If exists → read CSV and return
5. If not → raise FileNotFoundError

**Example Usage:**
```python
sect_raw = load_sector("nifty.csv")
```

**Dependencies:** `pandas`, `pathlib.Path`

**Raises:** `FileNotFoundError` with message: "Sector file not found: {csv_path}"

---
