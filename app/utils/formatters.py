"""
Formatting and display utilities for Streamlit application.

Provides functions for formatting currency, percentages, and other displays.
"""

import pandas as pd
from typing import Union, List
import logging

logger = logging.getLogger(__name__)


def format_currency(value: Union[int, float], currency: str = "₹") -> str:
    """
    Format value as currency string.
    
    Args:
        value (Union[int, float]): Value to format
        currency (str): Currency symbol (default: Indian Rupee)
        
    Returns:
        str: Formatted currency string
        
    Example:
        >>> format_currency(1234567.89)
        '₹ 12,34,567.89'
    """
    if pd.isna(value):
        return "N/A"
    
    # Handle negative values
    is_negative = value < 0
    abs_value = abs(value)
    
    # Format with thousand separators
    formatted = f"{abs_value:,.2f}"
    
    # Add currency symbol and handle negative
    if is_negative:
        return f"-{currency} {formatted}"
    return f"{currency} {formatted}"


def format_percentage(value: Union[int, float], decimal_places: int = 2) -> str:
    """
    Format value as percentage string.
    
    Args:
        value (Union[int, float]): Value to format (0.05 = 5%)
        decimal_places (int): Number of decimal places
        
    Returns:
        str: Formatted percentage string
        
    Example:
        >>> format_percentage(0.1234)
        '12.34%'
    """
    if pd.isna(value):
        return "N/A"
    
    percentage = value * 100
    return f"{percentage:.{decimal_places}f}%"


def format_number(value: Union[int, float], decimal_places: int = 2) -> str:
    """
    Format number with thousand separators.
    
    Args:
        value (Union[int, float]): Value to format
        decimal_places (int): Number of decimal places
        
    Returns:
        str: Formatted number string
        
    Example:
        >>> format_number(1234567.89)
        '12,34,567.89'
    """
    if pd.isna(value):
        return "N/A"
    
    return f"{value:,.{decimal_places}f}"


def format_date(date_value: Union[str, pd.Timestamp], date_format: str = "%d-%b-%Y") -> str:
    """
    Format date string.
    
    Args:
        date_value (Union[str, pd.Timestamp]): Date to format
        date_format (str): Format string
        
    Returns:
        str: Formatted date string
        
    Example:
        >>> format_date("2024-01-15")
        '15-Jan-2024'
    """
    if pd.isna(date_value):
        return "N/A"
    
    date_obj = pd.to_datetime(date_value)
    return date_obj.strftime(date_format)


def format_dataframe_display(
    df: pd.DataFrame,
    columns_config: dict = None,
    hide_index: bool = True
) -> pd.DataFrame:
    """
    Format DataFrame for better Streamlit display.
    
    Args:
        df (pd.DataFrame): DataFrame to format
        columns_config (dict): Dictionary mapping columns to format functions
        hide_index (bool): Whether to hide index
        
    Returns:
        pd.DataFrame: Formatted DataFrame
        
    Example:
        >>> config = {
        ...     'Amount': lambda x: format_currency(x),
        ...     'Return %': lambda x: format_percentage(x),
        ...     'Quantity': lambda x: format_number(x, 0)
        ... }
        >>> format_dataframe_display(df, columns_config=config)
    """
    df_display = df.copy()
    
    if columns_config:
        for col, format_func in columns_config.items():
            if col in df_display.columns:
                df_display[col] = df_display[col].apply(format_func)
    
    if hide_index:
        df_display.index.name = None
    
    return df_display


def get_color_for_value(
    value: Union[int, float],
    positive_color: str = "green",
    negative_color: str = "red",
    neutral_color: str = "gray"
) -> str:
    """
    Get color for value based on positivity/negativity.
    
    Args:
        value (Union[int, float]): Value to evaluate
        positive_color (str): Color for positive values
        negative_color (str): Color for negative values
        neutral_color (str): Color for zero/neutral
        
    Returns:
        str: Color name
        
    Example:
        >>> get_color_for_value(100)
        'green'
        >>> get_color_for_value(-50)
        'red'
    """
    if pd.isna(value):
        return neutral_color
    
    if value > 0:
        return positive_color
    elif value < 0:
        return negative_color
    else:
        return neutral_color


def format_symbol(symbol: str) -> str:
    """
    Standardize symbol formatting.
    
    Args:
        symbol (str): Stock symbol
        
    Returns:
        str: Standardized symbol
        
    Example:
        >>> format_symbol("tcs")
        'TCS'
    """
    return str(symbol).strip().upper()


def abbreviate_number(value: Union[int, float], decimal_places: int = 1) -> str:
    """
    Abbreviate large numbers (e.g., 1000000 -> 1.0M).
    
    Args:
        value (Union[int, float]): Value to abbreviate
        decimal_places (int): Decimal places in abbreviation
        
    Returns:
        str: Abbreviated number
        
    Example:
        >>> abbreviate_number(1500000)
        '1.5M'
        >>> abbreviate_number(5000)
        '5.0K'
    """
    if pd.isna(value):
        return "N/A"
    
    abs_value = abs(value)
    
    if abs_value >= 1_000_000:
        return f"{value / 1_000_000:.{decimal_places}f}M"
    elif abs_value >= 1_000:
        return f"{value / 1_000:.{decimal_places}f}K"
    else:
        return f"{value:.{decimal_places}f}"


def format_labels(values) -> list:
    """
    Format numeric currency values into compact Indian-style chart labels (₹K / ₹L).

    Args:
        values: Iterable of int/float monetary values (₹)

    Returns:
        list[str]: Same length as input; zeros become empty string.

    Example:
        >>> format_labels([45000, 150000, 0])
        ['₹45K', '₹1.5L', '']
    """
    result = []
    for x in values:
        if x == 0:
            result.append("")
        elif x < 100_000:
            result.append(f"₹{x / 1000:.0f}K")
        else:
            result.append(f"₹{x / 100_000:.1f}L")
    return result


def highlight_value(
    value: Union[int, float],
    threshold: float,
    operator: str = ">"
) -> bool:
    """
    Determine if value should be highlighted based on threshold.
    
    Args:
        value (Union[int, float]): Value to check
        threshold (float): Threshold value
        operator (str): Comparison operator ('>', '<', '>=', '<=', '==')
        
    Returns:
        bool: True if value meets highlight criteria
        
    Example:
        >>> highlight_value(100, 50, ">")
        True
    """
    if pd.isna(value):
        return False
    
    if operator == ">":
        return value > threshold
    elif operator == "<":
        return value < threshold
    elif operator == ">=":
        return value >= threshold
    elif operator == "<=":
        return value <= threshold
    elif operator == "==":
        return value == threshold
    
    return False
