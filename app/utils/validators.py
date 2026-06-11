"""
Data validation utilities for portfolio management.

Provides functions for validating and cleaning data before processing.
"""

import pandas as pd
from typing import Tuple, List
import logging

logger = logging.getLogger(__name__)


def validate_dataframe_columns(
    df: pd.DataFrame,
    required_columns: List[str],
    raise_error: bool = True
) -> Tuple[bool, str]:
    """
    Validate that DataFrame contains all required columns.
    
    Args:
        df (pd.DataFrame): DataFrame to validate
        required_columns (List[str]): List of required column names
        raise_error (bool): If True, raise ValueError on missing columns
        
    Returns:
        Tuple[bool, str]: (is_valid, message)
        
    Raises:
        ValueError: If raise_error=True and columns are missing
    """
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        message = f"Missing columns: {', '.join(missing_columns)}"
        logger.error(message)
        if raise_error:
            raise ValueError(message)
        return False, message
    
    return True, "All required columns present"


def validate_date_column(
    df: pd.DataFrame,
    column_name: str = "Date",
    date_format: str = None
) -> Tuple[bool, pd.DataFrame]:
    """
    Validate and convert date column to datetime.
    
    Args:
        df (pd.DataFrame): DataFrame with date column
        column_name (str): Name of date column
        date_format (str): Optional date format string
        
    Returns:
        Tuple[bool, pd.DataFrame]: (is_valid, df_with_datetime)
        
    Raises:
        ValueError: If column not found or conversion fails
    """
    if column_name not in df.columns:
        raise ValueError(f"Column '{column_name}' not found in DataFrame")
    
    try:
        df[column_name] = pd.to_datetime(df[column_name], format=date_format)
        logger.info(f"Successfully converted '{column_name}' to datetime")
        return True, df
    except Exception as e:
        logger.error(f"Error converting '{column_name}' to datetime: {e}")
        raise ValueError(f"Cannot convert '{column_name}' to datetime: {e}")


def validate_numeric_columns(
    df: pd.DataFrame,
    numeric_columns: List[str],
    non_negative: bool = False
) -> Tuple[bool, str]:
    """
    Validate that specified columns contain numeric values.
    
    Args:
        df (pd.DataFrame): DataFrame to validate
        numeric_columns (List[str]): Columns to validate
        non_negative (bool): If True, check values are >= 0
        
    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    for col in numeric_columns:
        if col not in df.columns:
            return False, f"Column '{col}' not found"
        
        if not pd.api.types.is_numeric_dtype(df[col]):
            return False, f"Column '{col}' is not numeric"
        
        if non_negative and (df[col] < 0).any():
            return False, f"Column '{col}' contains negative values"
    
    return True, "All numeric columns valid"


def validate_portfolio_data(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """
    Comprehensive validation for portfolio data.
    
    Args:
        df (pd.DataFrame): Portfolio DataFrame to validate
        
    Returns:
        Tuple[bool, List[str]]: (is_valid, list_of_errors)
    """
    errors = []
    
    # Check required columns
    required = ["Date", "Symbol", "Quantity", "Price", "Type"]
    missing = [col for col in required if col not in df.columns]
    if missing:
        errors.append(f"Missing columns: {', '.join(missing)}")
    
    # Check for empty DataFrame
    if df.empty:
        errors.append("DataFrame is empty")
    
    # Check data types
    if "Date" in df.columns:
        try:
            pd.to_datetime(df["Date"])
        except:
            errors.append("Invalid Date format")
    
    if "Symbol" in df.columns:
        if df["Symbol"].isna().any():
            errors.append("Symbol column contains NaN values")
    
    if "Type" in df.columns:
        valid_types = {"BUY", "SELL"}
        invalid = df[~df["Type"].isin(valid_types)]["Type"].unique()
        if len(invalid) > 0:
            errors.append(f"Invalid transaction types: {invalid}")
    
    # Check for NaN in numeric columns
    numeric_cols = ["Quantity", "Price"]
    for col in numeric_cols:
        if col in df.columns and df[col].isna().any():
            errors.append(f"Column '{col}' contains NaN values")
    
    return len(errors) == 0, errors


def remove_duplicate_rows(
    df: pd.DataFrame,
    subset: List[str] = None,
    keep: str = "first"
) -> pd.DataFrame:
    """
    Remove duplicate rows from DataFrame.
    
    Args:
        df (pd.DataFrame): DataFrame to clean
        subset (List[str]): Columns to consider for duplicates
        keep (str): 'first', 'last', or False (remove all duplicates)
        
    Returns:
        pd.DataFrame: DataFrame with duplicates removed
    """
    initial_rows = len(df)
    df_cleaned = df.drop_duplicates(subset=subset, keep=keep)
    removed_rows = initial_rows - len(df_cleaned)
    
    if removed_rows > 0:
        logger.info(f"Removed {removed_rows} duplicate rows")
    
    return df_cleaned


def handle_missing_values(
    df: pd.DataFrame,
    columns_to_drop: List[str] = None,
    fill_numeric: str = "mean",
    fill_categorical: str = "mode"
) -> pd.DataFrame:
    """
    Handle missing values in DataFrame.
    
    Args:
        df (pd.DataFrame): DataFrame with missing values
        columns_to_drop (List[str]): Columns to drop entirely
        fill_numeric (str): 'mean', 'median', 'forward_fill', or value
        fill_categorical (str): 'mode' or specific value
        
    Returns:
        pd.DataFrame: DataFrame with missing values handled
    """
    df = df.copy()
    
    # Drop specified columns
    if columns_to_drop:
        df = df.drop(columns=columns_to_drop, errors='ignore')
    
    # Handle numeric columns
    numeric_cols = df.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        if df[col].isna().any():
            if fill_numeric == "mean":
                df[col].fillna(df[col].mean(), inplace=True)
            elif fill_numeric == "median":
                df[col].fillna(df[col].median(), inplace=True)
            elif fill_numeric == "forward_fill":
                df[col].fillna(method='ffill', inplace=True)
            else:
                df[col].fillna(fill_numeric, inplace=True)
    
    # Handle categorical columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    for col in categorical_cols:
        if df[col].isna().any():
            if fill_categorical == "mode":
                mode_val = df[col].mode()[0] if not df[col].mode().empty else "Unknown"
                df[col].fillna(mode_val, inplace=True)
            else:
                df[col].fillna(fill_categorical, inplace=True)
    
    return df
