"""
Date utilities for financial year calculations and date operations.

Provides functions for handling Indian financial year (FY) and date operations.
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Tuple, Optional, Union
from pandas.api.types import is_numeric_dtype
import logging

logger = logging.getLogger(__name__)

# Financial Year Configuration (India)
FY_START_MONTH = 4  # April
FY_END_MONTH = 3    # March


def get_financial_year(date: pd.Timestamp) -> int:
    """
    Get financial year for a given date (India FY: Apr-Mar).
    
    Args:
        date (pd.Timestamp): Date to get financial year for
        
    Returns:
        int: Financial year (e.g., 2024 for FY 2023-24)
        
    Example:
        >>> get_financial_year(pd.Timestamp("2024-01-15"))
        2024
        >>> get_financial_year(pd.Timestamp("2024-05-15"))
        2025
    """
    date = pd.to_datetime(date)
    year = date.year
    
    # If month is >= 4 (Apr onwards), it's the next financial year
    if date.month >= FY_START_MONTH:
        return year + 1
    else:
        return year


def get_fy_range(financial_year: int) -> Tuple[datetime, datetime]:
    """
    Get start and end dates for a financial year.
    
    Args:
        financial_year (int): Financial year (e.g., 2024 for FY 2023-24)
        
    Returns:
        Tuple[datetime, datetime]: (start_date, end_date)
        
    Example:
        >>> start, end = get_fy_range(2024)
        >>> print(start, end)
        2023-04-01 00:00:00 2024-03-31 00:00:00
    """
    start_year = financial_year - 1
    start_date = datetime(start_year, FY_START_MONTH, 1)
    end_date = datetime(financial_year, FY_END_MONTH, 31)
    
    return start_date, end_date


def filter_by_financial_year(
    df: pd.DataFrame,
    financial_year: int,
    date_column: str = "Date"
) -> pd.DataFrame:
    """
    Filter DataFrame by financial year.
    
    Args:
        df (pd.DataFrame): DataFrame with date column
        financial_year (int): Financial year to filter for
        date_column (str): Name of date column
        
    Returns:
        pd.DataFrame: Filtered DataFrame
        
    Example:
        >>> df_fy = filter_by_financial_year(df, 2024)
    """
    if date_column not in df.columns:
        raise ValueError(f"Column '{date_column}' not found in DataFrame")
    
    start_date, end_date = get_fy_range(financial_year)
    
    df_copy = df.copy()
    df_copy[date_column] = pd.to_datetime(df_copy[date_column])
    
    filtered_df = df_copy[
        (df_copy[date_column] >= start_date) &
        (df_copy[date_column] <= end_date)
    ]
    
    logger.info(f"Filtered {len(filtered_df)} rows for FY {financial_year-1}-{financial_year}")
    return filtered_df


def get_current_financial_year() -> int:
    """
    Get current financial year.
    
    Returns:
        int: Current financial year
        
    Example:
        >>> fy = get_current_financial_year()
        >>> print(f"Current FY: {fy-1}-{fy}")
    """
    today = pd.Timestamp.today()
    return get_financial_year(today)


def get_financial_year_label(financial_year: int) -> str:
    """
    Get formatted financial year label.
    
    Args:
        financial_year (int): Financial year
        
    Returns:
        str: Formatted label (e.g., "FY 2023-24")
        
    Example:
        >>> get_financial_year_label(2024)
        'FY 2023-24'
    """
    prev_year = financial_year - 1
    return f"FY {prev_year}-{str(financial_year)[-2:]}"


def get_52week_dates() -> Tuple[datetime, datetime]:
    """
    Get start and end dates for 52-week period from today.
    
    Returns:
        Tuple[datetime, datetime]: (start_date_52w_ago, today)
        
    Example:
        >>> start_52w, today = get_52week_dates()
    """
    today = pd.Timestamp.today()
    start_52w = today - timedelta(days=365)
    
    return start_52w, today


def filter_by_date_range(
    df: pd.DataFrame,
    start_date: Union[str, pd.Timestamp],
    end_date: Union[str, pd.Timestamp],
    date_column: str = "Date"
) -> pd.DataFrame:
    """
    Filter DataFrame by date range.
    
    Args:
        df (pd.DataFrame): DataFrame with date column
        start_date (Union[str, pd.Timestamp]): Start date
        end_date (Union[str, pd.Timestamp]): End date
        date_column (str): Name of date column
        
    Returns:
        pd.DataFrame: Filtered DataFrame
        
    Example:
        >>> df_filtered = filter_by_date_range(
        ...     df,
        ...     "2024-01-01",
        ...     "2024-12-31"
        ... )
    """
    if date_column not in df.columns:
        raise ValueError(f"Column '{date_column}' not found in DataFrame")
    
    df_copy = df.copy()
    df_copy[date_column] = pd.to_datetime(df_copy[date_column])
    
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    
    if start > end:
        raise ValueError("start_date must be before end_date")
    
    filtered_df = df_copy[
        (df_copy[date_column] >= start) &
        (df_copy[date_column] <= end)
    ]
    
    return filtered_df


def get_business_days_count(
    start_date: Union[str, pd.Timestamp],
    end_date: Union[str, pd.Timestamp]
) -> int:
    """
    Get count of business days between two dates.
    
    Args:
        start_date (Union[str, pd.Timestamp]): Start date
        end_date (Union[str, pd.Timestamp]): End date
        
    Returns:
        int: Number of business days
        
    Example:
        >>> days = get_business_days_count("2024-01-01", "2024-12-31")
    """
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    
    business_days = pd.bdate_range(start=start, end=end)
    return len(business_days)


def round_to_nearest_date(
    date: pd.Timestamp,
    frequency: str = "D"
) -> pd.Timestamp:
    """
    Round date to nearest frequency.
    
    Args:
        date (pd.Timestamp): Date to round
        frequency (str): Frequency ('D'=day, 'M'=month, 'Q'=quarter, 'Y'=year)
        
    Returns:
        pd.Timestamp: Rounded date
        
    Example:
        >>> round_to_nearest_date(pd.Timestamp("2024-01-15"), "M")
        Timestamp('2024-01-31 00:00:00', freq='M')
    """
    date = pd.to_datetime(date)
    
    if frequency == "D":
        return date
    elif frequency == "M":
        return date + pd.tseries.offsets.MonthEnd(0)
    elif frequency == "Q":
        return date + pd.tseries.offsets.QuarterEnd(0)
    elif frequency == "Y":
        return date + pd.tseries.offsets.YearEnd(0)
    else:
        raise ValueError(f"Unknown frequency: {frequency}")


def get_year_ago_date(date: Optional[pd.Timestamp] = None) -> pd.Timestamp:
    """
    Get date from one year ago.
    
    Args:
        date (Optional[pd.Timestamp]): Reference date (default: today)
        
    Returns:
        pd.Timestamp: Date one year ago
        
    Example:
        >>> year_ago = get_year_ago_date()
    """
    if date is None:
        date = pd.Timestamp.today()
    else:
        date = pd.to_datetime(date)
    
    return date - pd.DateOffset(years=1)


def get_month_ago_date(months: int = 1) -> pd.Timestamp:
    """
    Get date from N months ago.

    Args:
        months (int): Number of months ago

    Returns:
        pd.Timestamp: Date N months ago

    Example:
        >>> three_months_ago = get_month_ago_date(3)
    """
    return pd.Timestamp.today() - pd.DateOffset(months=months)


def to_datetime_excel(series: pd.Series) -> pd.Series:
    """
    Convert a Series of Excel serial date numbers or date strings to datetime64.

    Args:
        series (pd.Series): Column of raw date values — numeric (Excel serial) or string

    Returns:
        pd.Series: datetime64[ns]; unparseable entries become NaT

    Example:
        >>> df["EventDate"] = to_datetime_excel(df["EventDate"])
    """
    if is_numeric_dtype(series):
        return pd.to_datetime(series, unit="D", origin="1899-12-30", errors="coerce")
    return pd.to_datetime(series, errors="coerce")


def fiscal_year_label(dt: pd.Timestamp) -> str:
    """
    Return the Indian Financial Year label (Apr–Mar) for a given date.

    Args:
        dt (pd.Timestamp): Any valid pandas Timestamp

    Returns:
        str: Label in the form "FY2024-25"

    Example:
        >>> fiscal_year_label(pd.Timestamp("2024-11-15"))
        'FY2024-25'
        >>> fiscal_year_label(pd.Timestamp("2024-02-01"))
        'FY2023-24'
    """
    y = dt.year
    if dt.month >= 4:
        return f"FY{y}-{str(y + 1)[-2:]}"
    return f"FY{y - 1}-{str(y)[-2:]}"


def fiscal_year_end_dt(fy_label: str) -> pd.Timestamp:
    """
    Return the FY-end date (31 March of the closing year) for a FY label string.

    Args:
        fy_label (str): Label in the form "FY2024-25"

    Returns:
        pd.Timestamp: 31 March of the FY's closing year

    Example:
        >>> fiscal_year_end_dt("FY2024-25")
        Timestamp('2025-03-31 00:00:00')
    """
    sy = int(fy_label[2:6])
    ey_short = int(fy_label[-2:])
    ey_full = (sy // 100) * 100 + ey_short
    return pd.Timestamp(year=ey_full, month=3, day=31)
