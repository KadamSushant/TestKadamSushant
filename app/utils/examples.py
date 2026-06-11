"""
Usage examples for app/utils/ utilities.

This file demonstrates how to use the utility functions in the utils directory.
"""

import pandas as pd
from app.utils.validators import (
    validate_dataframe_columns,
    validate_portfolio_data,
    remove_duplicate_rows
)
from app.utils.formatters import (
    format_currency,
    format_percentage,
    get_color_for_value,
    abbreviate_number
)
from app.utils.date_utils import (
    get_financial_year,
    get_fy_range,
    filter_by_financial_year,
    get_current_financial_year
)
from app.utils.streamlit_helpers import (
    initialize_session_state,
    show_error_message,
    create_metric_columns
)


# Example 1: Data Validation
def example_validate_data():
    """Example of data validation."""
    
    # Load portfolio data
    df = pd.read_csv("data/raw/portfolio.csv")
    
    # Validate required columns
    is_valid, message = validate_dataframe_columns(
        df,
        required_columns=["Date", "Symbol", "Quantity", "Price", "Type"]
    )
    
    if is_valid:
        print(f"✓ {message}")
    else:
        print(f"✗ {message}")
    
    # Comprehensive portfolio validation
    is_valid, errors = validate_portfolio_data(df)
    
    if is_valid:
        print("✓ Portfolio data is valid")
    else:
        print("✗ Validation errors:")
        for error in errors:
            print(f"  - {error}")
    
    # Remove duplicates
    df_clean = remove_duplicate_rows(df, subset=["Date", "Symbol", "Type"])
    print(f"Cleaned {len(df) - len(df_clean)} duplicate rows")


# Example 2: Formatting Values
def example_formatting():
    """Example of formatting utilities."""
    
    # Currency formatting
    amount = 1234567.89
    print(f"Currency: {format_currency(amount)}")  # ₹ 12,34,567.89
    
    # Percentage formatting
    return_pct = 0.1234
    print(f"Percentage: {format_percentage(return_pct)}")  # 12.34%
    
    # Abbreviate numbers
    portfolio_value = 5000000
    print(f"Abbreviated: {abbreviate_number(portfolio_value)}")  # 5.0M
    
    # Color for value
    gain = 5000
    loss = -2000
    print(f"Gain color: {get_color_for_value(gain)}")    # green
    print(f"Loss color: {get_color_for_value(loss)}")    # red


# Example 3: Financial Year Operations
def example_financial_year():
    """Example of financial year utilities."""
    
    # Get financial year for dates
    date1 = pd.Timestamp("2024-01-15")  # FY 2023-24
    date2 = pd.Timestamp("2024-05-15")  # FY 2024-25
    
    print(f"FY for 2024-01-15: {get_financial_year(date1)}")  # 2024
    print(f"FY for 2024-05-15: {get_financial_year(date2)}")  # 2025
    
    # Get current financial year
    current_fy = get_current_financial_year()
    print(f"Current FY: {current_fy - 1}-{current_fy}")
    
    # Get FY date range
    start, end = get_fy_range(2024)
    print(f"FY 2024 Range: {start.date()} to {end.date()}")
    
    # Filter data by financial year
    df = pd.read_csv("data/raw/portfolio.csv")
    df_fy = filter_by_financial_year(df, 2024)
    print(f"Records in FY 2024: {len(df_fy)}")


# Example 4: Streamlit Integration
def example_streamlit_integration():
    """Example of Streamlit helper utilities."""
    
    import streamlit as st
    
    # Initialize session state
    initialize_session_state({
        "portfolio_df": None,
        "selected_symbol": "TCS",
        "show_details": False,
        "analysis_type": "Overview"
    })
    
    st.title("Portfolio Manager")
    
    # Display metrics
    metrics = {
        "Total Portfolio Value": {
            "value": format_currency(5000000),
            "delta": "+5.2%"
        },
        "Total Gain/Loss": {
            "value": format_currency(500000),
            "delta": "+12.5%"
        },
        "Win Rate": {
            "value": format_percentage(0.65)
        }
    }
    create_metric_columns(metrics, columns=3)
    
    # Display data
    if st.session_state.portfolio_df is not None:
        st.subheader("Portfolio Holdings")
        st.dataframe(st.session_state.portfolio_df)


# Example 5: Complete Data Pipeline
def example_data_pipeline():
    """Example of complete data processing pipeline using utilities."""
    
    try:
        # 1. Load data
        df = pd.read_csv("data/raw/portfolio.csv")
        print("✓ Data loaded")
        
        # 2. Validate data
        is_valid, errors = validate_portfolio_data(df)
        if not is_valid:
            raise ValueError(f"Validation failed: {errors}")
        print("✓ Data validated")
        
        # 3. Clean data
        df = remove_duplicate_rows(df, subset=["Date", "Symbol"])
        print("✓ Duplicates removed")
        
        # 4. Filter by FY
        df_fy = filter_by_financial_year(df, 2024)
        print(f"✓ Filtered to FY 2024: {len(df_fy)} records")
        
        # 5. Format for display
        df_display = df_fy.copy()
        df_display["Amount"] = df_display["Amount"].apply(format_currency)
        df_display["Return %"] = df_display["Return %"].apply(format_percentage)
        
        print("✓ Data formatted for display")
        print(df_display.head())
        
    except Exception as e:
        print(f"✗ Pipeline error: {e}")


# Example 6: Advanced Formatting
def example_advanced_formatting():
    """Example of advanced formatting utilities."""
    
    # Sample portfolio data
    portfolio = {
        "Symbol": ["TCS", "INFY", "HDFC"],
        "Holdings": [100, 50, 25],
        "Current Price": [4250, 1890, 2100],
        "Gain Loss": [0.12, -0.05, 0.08]
    }
    df = pd.DataFrame(portfolio)
    
    # Create formatted display
    df_formatted = df.copy()
    df_formatted["Current Price"] = df_formatted["Current Price"].apply(
        lambda x: format_currency(x)
    )
    df_formatted["Gain Loss"] = df_formatted["Gain Loss"].apply(
        lambda x: format_percentage(x)
    )
    df_formatted["Holdings"] = df_formatted["Holdings"].apply(
        lambda x: format_number(x, 0)
    )
    
    print("Formatted Portfolio:")
    print(df_formatted)


if __name__ == "__main__":
    print("=== App Utils Examples ===\n")
    
    print("1. Data Validation Example:")
    print("-" * 40)
    # example_validate_data()
    
    print("\n2. Formatting Example:")
    print("-" * 40)
    example_formatting()
    
    print("\n3. Financial Year Example:")
    print("-" * 40)
    # example_financial_year()
    
    print("\n4. Advanced Formatting Example:")
    print("-" * 40)
    example_advanced_formatting()
