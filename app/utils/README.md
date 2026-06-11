# App Utils Directory

This directory contains reusable utility functions organized by functionality.

## 📁 Files Overview

### 1. **validators.py** - Data Validation Utilities
Functions for validating and cleaning data before processing.

**Key Functions:**
- `validate_dataframe_columns()` - Check if DataFrame has required columns
- `validate_date_column()` - Validate and convert date columns
- `validate_numeric_columns()` - Verify numeric columns
- `validate_portfolio_data()` - Comprehensive portfolio data validation
- `remove_duplicate_rows()` - Remove duplicate rows
- `handle_missing_values()` - Handle NaN/missing values

**Example:**
```python
from app.utils.validators import validate_portfolio_data

is_valid, errors = validate_portfolio_data(df)
if not is_valid:
    print(f"Errors: {errors}")
```

---

### 2. **formatters.py** - Display Formatting Utilities
Functions for formatting values for display in UI.

**Key Functions:**
- `format_currency()` - Format as currency (₹ 1,23,456.78)
- `format_percentage()` - Format as percentage (12.34%)
- `format_number()` - Format with thousand separators
- `format_date()` - Format date strings
- `get_color_for_value()` - Get color based on positive/negative
- `abbreviate_number()` - Abbreviate large numbers (1.5M, 5.0K)
- `highlight_value()` - Check if value meets threshold

**Example:**
```python
from app.utils.formatters import format_currency, format_percentage

amount = 1234567.89
print(format_currency(amount))      # ₹ 12,34,567.89

return_pct = 0.1234
print(format_percentage(return_pct)) # 12.34%
```

---

### 3. **date_utils.py** - Financial Year & Date Utilities
Functions for handling Indian financial year (April-March) and date operations.

**Key Functions:**
- `get_financial_year()` - Get FY for a date (Apr-Mar cycle)
- `get_fy_range()` - Get start/end dates for a FY
- `get_current_financial_year()` - Get current FY
- `filter_by_financial_year()` - Filter data by FY
- `filter_by_date_range()` - Filter data by date range
- `get_52week_dates()` - Get 52-week date range
- `get_year_ago_date()` - Get date one year ago
- `get_month_ago_date()` - Get date N months ago

**Example:**
```python
from app.utils.date_utils import get_financial_year, filter_by_financial_year

# Get FY for a date (India: Apr-Mar)
fy = get_financial_year(pd.Timestamp("2024-05-15"))
print(f"FY: {fy}")  # 2025

# Filter DataFrame by FY
df_fy = filter_by_financial_year(df, 2024)
```

**Financial Year Reference (India):**
- FY 2023-24: April 1, 2023 to March 31, 2024
- FY 2024-25: April 1, 2024 to March 31, 2025

---

### 4. **streamlit_helpers.py** - Streamlit UI Utilities
Functions for common Streamlit UI operations and state management.

**Key Functions:**
- `initialize_session_state()` - Initialize session state defaults
- `get_session_value()` - Get value from session state
- `set_session_value()` - Set value in session state
- `show_error_message()` - Display error in UI
- `show_success_message()` - Display success message
- `create_metric_columns()` - Display metrics in columns
- `create_filter_sidebar()` - Create standard filter sidebar
- `create_dataframe_display()` - Display DataFrame
- `download_dataframe_as_csv()` - Add CSV download button
- `show_loading_spinner()` - Context manager for loading
- `create_tabs()` - Create tabbed interface

**Example:**
```python
from app.utils.streamlit_helpers import (
    initialize_session_state,
    create_metric_columns
)
import streamlit as st

# Initialize session state
initialize_session_state({
    "portfolio_df": None,
    "selected_symbol": "TCS"
})

# Display metrics
metrics = {
    "Total Value": {"value": "₹ 5,00,000", "delta": "+5%"},
    "Gain/Loss": {"value": "₹ 50,000"}
}
create_metric_columns(metrics, columns=3)
```

---

### 5. **examples.py** - Usage Examples
Complete examples demonstrating how to use utilities.

**Example Sections:**
- Data validation pipeline
- Formatting values
- Financial year operations
- Streamlit integration
- Complete data processing pipeline

**Run Examples:**
```bash
python -m app.utils.examples
```

---

## 🚀 Quick Start

### Import and Use
```python
# Data validation
from app.utils.validators import validate_portfolio_data

# Display formatting
from app.utils.formatters import format_currency, format_percentage

# Financial year utilities
from app.utils.date_utils import get_financial_year, filter_by_financial_year

# Streamlit helpers
from app.utils.streamlit_helpers import initialize_session_state
```

### Common Workflows

#### Workflow 1: Load and Validate Data
```python
import pandas as pd
from app.utils.validators import validate_portfolio_data, remove_duplicate_rows
from app.utils.formatters import format_currency

# Load data
df = pd.read_csv("data/raw/portfolio.csv")

# Validate
is_valid, errors = validate_portfolio_data(df)
if not is_valid:
    print(f"Validation errors: {errors}")

# Clean
df = remove_duplicate_rows(df)

# Format for display
df["Amount"] = df["Amount"].apply(format_currency)
```

#### Workflow 2: Filter by Financial Year
```python
from app.utils.date_utils import (
    get_financial_year,
    filter_by_financial_year,
    get_current_financial_year
)

# Get current FY
current_fy = get_current_financial_year()
print(f"Current FY: {current_fy - 1}-{current_fy}")

# Filter data
df_fy = filter_by_financial_year(df, current_fy)
print(f"Records in current FY: {len(df_fy)}")
```

#### Workflow 3: Streamlit Dashboard
```python
import streamlit as st
from app.utils.streamlit_helpers import (
    initialize_session_state,
    create_metric_columns,
    create_tabs
)
from app.utils.formatters import format_currency, format_percentage

# Initialize
initialize_session_state({"portfolio": None})

# Display metrics
metrics = {
    "Portfolio Value": {"value": format_currency(5000000)},
    "Today's Gain": {"value": format_percentage(0.025), "delta": "+2.5%"}
}
create_metric_columns(metrics, columns=2)

# Create tabs
tab1, tab2 = create_tabs(["Overview", "Analysis"])
with tab1:
    st.write("Portfolio overview")
with tab2:
    st.write("Detailed analysis")
```

---

## 📊 Data Processing Pipeline

```
Raw Data
   ↓
validate_portfolio_data()
   ↓
remove_duplicate_rows()
   ↓
handle_missing_values()
   ↓
filter_by_financial_year()
   ↓
Format with formatters
   ↓
Display in Streamlit
```

---

## 🔧 Best Practices

### 1. Always Validate Data First
```python
from app.utils.validators import validate_portfolio_data

is_valid, errors = validate_portfolio_data(df)
if not is_valid:
    raise ValueError(f"Invalid data: {errors}")
```

### 2. Use Financial Year Utilities for India
```python
from app.utils.date_utils import get_financial_year

# Correct FY calculation for India (Apr-Mar)
fy = get_financial_year(date)
```

### 3. Format for User Display
```python
from app.utils.formatters import format_currency, format_percentage

# Always format numbers for display
display_value = format_currency(1234567.89)  # ₹ 12,34,567.89
```

### 4. Initialize Session State Early
```python
from app.utils.streamlit_helpers import initialize_session_state

# Initialize at app startup
initialize_session_state({
    "portfolio_df": None,
    "selected_symbol": None
})
```

---

## 📝 Type Hints

All functions include proper type hints for better IDE support:

```python
def validate_portfolio_data(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """Validates portfolio data and returns errors."""
    ...
```

---

## 🧪 Testing

Test utilities in isolation:

```bash
# Test validators
python -c "from app.utils.validators import validate_portfolio_data; ..."

# Run examples
python -m app.utils.examples
```

---

## 📚 Related Documentation

- [API_DOCUMENTATION.md](../../API_DOCUMENTATION.md) - Full API reference
- [ARCHITECTURE.md](../../ARCHITECTURE.md) - System architecture
- [DEVELOPMENT.md](../../DEVELOPMENT.md) - Development guidelines

---

## ✅ Checklist for Using Utils

- [ ] Import required utilities
- [ ] Validate input data
- [ ] Handle errors gracefully
- [ ] Format for display
- [ ] Initialize session state (if using Streamlit)
- [ ] Test with sample data

