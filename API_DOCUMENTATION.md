# API Documentation

## Overview

This document describes the available functions and modules in the Portfolio Management application.

## Module: scripts/data_processor.py

### data_processor Module

Functions for data processing and financial calculations.

#### `clean_portfolio_data(filepath: str) -> pd.DataFrame`

Cleans and validates portfolio data from input file.

**Parameters:**
- `filepath` (str): Path to the input Excel or CSV file

**Returns:**
- `pd.DataFrame`: Cleaned portfolio data

**Raises:**
- `FileNotFoundError`: If file does not exist
- `ValueError`: If data format is invalid

**Example:**
```python
from scripts.data_processor import clean_portfolio_data

df = clean_portfolio_data('data/raw/portfolio.xlsx')
```

---

#### `calculate_portfolio_metrics(df: pd.DataFrame) -> dict`

Calculates key portfolio metrics.

**Parameters:**
- `df` (pd.DataFrame): Portfolio data with columns: Symbol, Quantity, Price, Date

**Returns:**
- `dict`: Dictionary with metrics:
  - `total_value` (float): Total portfolio value
  - `total_gain_loss` (float): Total profit/loss
  - `win_rate` (float): Percentage of winning trades
  - `average_return` (float): Average return percentage

**Raises:**
- `ValueError`: If required columns are missing
- `ZeroDivisionError`: If no valid transactions found

**Example:**
```python
metrics = calculate_portfolio_metrics(df)
print(f"Total Value: ${metrics['total_value']:.2f}")
print(f"Average Return: {metrics['average_return']:.2f}%")
```

---

#### `aggregate_by_period(df: pd.DataFrame, period: str = 'monthly') -> pd.DataFrame`

Aggregates portfolio data by time period.

**Parameters:**
- `df` (pd.DataFrame): Portfolio data with Date column
- `period` (str): Aggregation period - 'daily', 'weekly', 'monthly', 'quarterly', 'yearly'

**Returns:**
- `pd.DataFrame`: Aggregated data

**Example:**
```python
monthly_data = aggregate_by_period(df, period='monthly')
```

---

#### `calculate_52week_zones(df: pd.DataFrame, symbol: str) -> dict`

Calculates 52-week high, low, and trading zones.

**Parameters:**
- `df` (pd.DataFrame): Portfolio data
- `symbol` (str): Stock symbol to analyze

**Returns:**
- `dict`: Dictionary with:
  - `52w_high` (float): 52-week high price
  - `52w_low` (float): 52-week low price
  - `current_price` (float): Current price
  - `position_in_range` (float): Percentage position in 52W range
  - `zone` (str): 'Low', 'Mid', 'High'

**Example:**
```python
zones = calculate_52week_zones(df, 'TCS')
print(f"52W High: {zones['52w_high']}")
print(f"Current Zone: {zones['zone']}")
```

---

#### `calculate_dividends(holdings: pd.DataFrame, dividends: pd.DataFrame) -> pd.DataFrame`

Calculates dividend amounts for holdings.

**Parameters:**
- `holdings` (pd.DataFrame): Holdings data with Date, Symbol, Quantity
- `dividends` (pd.DataFrame): Dividends data with Symbol, ExDate, DividendPerShare

**Returns:**
- `pd.DataFrame`: Dividend calculations

**Example:**
```python
dividend_results = calculate_dividends(holdings_df, dividends_df)
```

---

## Module: config/config.py

### Configuration Module

Application configuration and constants.

#### `get_config() -> dict`

Returns application configuration.

**Returns:**
- `dict`: Configuration dictionary with keys:
  - `DEBUG`: Debug mode
  - `LOG_LEVEL`: Logging level
  - `DATA_PATH`: Data directory
  - `ANALYSIS_THRESHOLDS`: Analysis thresholds

**Example:**
```python
from config.config import get_config

config = get_config()
debug_mode = config['DEBUG']
```

---

#### Constants

##### Financial Year Configuration
```python
FY_START_MONTH = 4      # April
FY_END_MONTH = 3        # March
```

##### Analysis Thresholds
```python
THRESHOLD_NEAR_52W_HIGH = 0.95   # 95% of 52W high
THRESHOLD_NEAR_52W_LOW = 1.05    # 105% of 52W low (5% above low)
MIN_TRANSACTION_VALUE = 100      # Minimum transaction value
```

---

## Streamlit Components

### Page Functions

#### `show_home()`

Renders the home page with portfolio summary.

**Location:** `app/main.py`

---

#### `show_analysis()`

Renders the analysis page with detailed metrics and charts.

**Location:** `app/main.py`

---

#### `show_about()`

Renders the about page with application information.

**Location:** `app/main.py`

---

## Data Models

### Portfolio DataFrame

Expected structure for portfolio data:

| Column | Type | Description |
|--------|------|-------------|
| `Date` | datetime | Transaction date |
| `Symbol` | string | Stock symbol |
| `Quantity` | int | Number of shares |
| `Price` | float | Price per share |
| `Type` | string | 'BUY' or 'SELL' |
| `Amount` | float | Total transaction amount |

### Holdings DataFrame

| Column | Type | Description |
|--------|------|-------------|
| `Date` | datetime | Holding date |
| `Symbol` | string | Stock symbol |
| `Quantity` | int | Quantity held |
| `Price` | float | Price per share |
| `Value` | float | Total holding value |

### Dividends DataFrame

| Column | Type | Description |
|--------|------|-------------|
| `Symbol` | string | Stock symbol |
| `ExDate` | datetime | Ex-dividend date |
| `PaymentDate` | datetime | Payment date |
| `DividendPerShare` | float | Dividend amount per share |

---

## Error Codes

| Code | Error | Description |
|------|-------|-------------|
| 400 | ValidationError | Input data validation failed |
| 404 | FileNotFoundError | Required file not found |
| 500 | ProcessingError | Data processing failed |
| 501 | ConfigurationError | Configuration issue |

---

## Usage Examples

### Example 1: Load and Analyze Portfolio

```python
from scripts.data_processor import (
    clean_portfolio_data,
    calculate_portfolio_metrics,
    aggregate_by_period
)

# Load and clean data
df = clean_portfolio_data('data/raw/portfolio.xlsx')

# Calculate metrics
metrics = calculate_portfolio_metrics(df)
print(f"Portfolio Value: ${metrics['total_value']:,.2f}")

# Aggregate by month
monthly = aggregate_by_period(df, 'monthly')
print(monthly.head())
```

### Example 2: Analyze Trading Behavior

```python
from scripts.data_processor import calculate_52week_zones

# Get zones for multiple symbols
symbols = ['TCS', 'INFY', 'HDFC']
for symbol in symbols:
    zones = calculate_52week_zones(df, symbol)
    print(f"{symbol}: {zones['zone']} Zone")
```

### Example 3: Streamlit Integration

```python
import streamlit as st
from scripts.data_processor import clean_portfolio_data

@st.cache_data
def load_portfolio():
    return clean_portfolio_data('data/raw/portfolio.xlsx')

df = load_portfolio()

st.title("Portfolio Analysis")
st.dataframe(df)

# Display metrics
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Portfolio Value", "$1,234,567")
with col2:
    st.metric("Today's Gain", "+2.5%", "🟢")
with col3:
    st.metric("Win Rate", "65%")
```

---

## Common Patterns

### Pattern 1: Data Validation

```python
def validate_portfolio_data(df: pd.DataFrame) -> bool:
    """Validate portfolio data structure."""
    required_columns = ['Date', 'Symbol', 'Quantity', 'Price']
    if not all(col in df.columns for col in required_columns):
        raise ValueError(f"Missing required columns: {required_columns}")
    return True
```

### Pattern 2: Error Handling

```python
import logging

logger = logging.getLogger(__name__)

try:
    df = clean_portfolio_data(filepath)
except FileNotFoundError:
    logger.error(f"File not found: {filepath}")
except ValueError as e:
    logger.error(f"Validation error: {e}")
```

### Pattern 3: Performance Optimization

```python
@st.cache_data
def expensive_calculation(data):
    """Cache expensive computations."""
    # Large calculations here
    return result
```

---

## Best Practices

1. **Always validate input data** before processing
2. **Use caching** for expensive operations
3. **Handle errors gracefully** with meaningful messages
4. **Log important events** for debugging
5. **Document functions** with clear docstrings
6. **Use type hints** for better IDE support
7. **Test edge cases** in unit tests

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2024-01-15 | Initial release |

---

## Support

For questions or issues, please refer to:
- [SETUP.md](SETUP.md) - Installation help
- [DEVELOPMENT.md](DEVELOPMENT.md) - Development guidelines
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
