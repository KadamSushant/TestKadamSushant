"""
Data Processing Utilities

Helper functions for data processing and manipulation.
"""

import pandas as pd
import numpy as np


def load_data(filepath: str) -> pd.DataFrame:
    """
    Load data from a CSV file.
    
    Args:
        filepath: Path to the CSV file
        
    Returns:
        DataFrame containing the loaded data
    """
    try:
        df = pd.read_csv(filepath)
        return df
    except FileNotFoundError:
        print(f"File not found: {filepath}")
        return None
    except Exception as e:
        print(f"Error loading file: {str(e)}")
        return None


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean data by handling missing values and duplicates.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Cleaned DataFrame
    """
    # Remove duplicates
    df = df.drop_duplicates()
    
    # Handle missing values
    df = df.dropna()
    
    return df


def aggregate_data(df: pd.DataFrame, group_by: str, agg_func: str = 'sum') -> pd.DataFrame:
    """
    Aggregate data by a specific column.
    
    Args:
        df: Input DataFrame
        group_by: Column to group by
        agg_func: Aggregation function (sum, mean, count, etc.)
        
    Returns:
        Aggregated DataFrame
    """
    if group_by not in df.columns:
        raise ValueError(f"Column '{group_by}' not found in DataFrame")
    
    return df.groupby(group_by).agg(agg_func)


def get_summary_stats(df: pd.DataFrame) -> dict:
    """
    Get summary statistics for numeric columns.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Dictionary containing summary statistics
    """
    return df.describe().to_dict()


if __name__ == "__main__":
    # Example usage
    print("Data Processing Module")
    print("Use this module to load, clean, and process data")
