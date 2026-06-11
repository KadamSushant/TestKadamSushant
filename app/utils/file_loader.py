"""
File loading utilities for portfolio management.

Provides functions for loading data files from the data/raw/ folder
with proper validation and error handling.
"""

import pandas as pd
from pathlib import Path
from typing import Optional
import logging
import re

logger = logging.getLogger(__name__)

# Configuration: Toggle between Ex Date and Final Date for dividend processing
USE_EX_DATE = True


def extract_bonus_ratio(purpose_text: str) -> Optional[float]:
    """
    Extract bonus multiplier from corporate action description text.
    
    Args:
        purpose_text (str): Text like "Bonus 1:2" or "Bonus 2:3"
        
    Returns:
        float: Multiplier for share adjustment (e.g., 1.5 for "Bonus 1:2")
        None: If no bonus pattern found or parse error
        
    Example:
        >>> extract_bonus_ratio("Bonus 1:2")  # Returns 1.5
        >>> extract_bonus_ratio("Bonus 2:1")  # Returns 3.0
        >>> extract_bonus_ratio("No bonus")   # Returns None
    """
    try:
        pattern = r'Bonus\s*(\d{1,3})\s*:\s*(\d{1,3})'
        match = re.search(pattern, str(purpose_text), re.IGNORECASE)
        
        if match:
            bonus_before = float(match.group(1))
            bonus_after = float(match.group(2))
            multiplier = (bonus_before + bonus_after) / bonus_after
            #logger.info(f"Extracted bonus ratio: {bonus_before}:{bonus_after} = {multiplier}")
            return multiplier
        
        return None
        
    except Exception as e:
        logger.warning(f"Error extracting bonus ratio from '{purpose_text}': {e}")
        return None


def extract_split_ratio(purpose_text: str) -> Optional[float]:
    """
    Extract stock split multiplier from corporate action description.
    
    Args:
        purpose_text (str): Text like "From Rs 10/- Per Share To Rs 2/- Per Share"
        
    Returns:
        float: Multiplier for share adjustment (e.g., 5.0 for 1:5 split)
        None: If no split pattern found or parse error
        
    Example:
        >>> extract_split_ratio("From Rs 10/- Per Share To Rs 2/- Per Share")  # Returns 5.0
        >>> extract_split_ratio("From Rs 100 To Rs 10")  # Returns 10.0
        >>> extract_split_ratio("No split")  # Returns None
    """
    try:
        pattern = r'From\s*(?:Rs|Re)\s*(\d{1,3}(?:\.\d+)?)\s*(?:/-)?\s*(?:Per\s*Share)?\s*.*?To\s*(?:Rs|Re)\s*(\d{1,3}(?:\.\d+)?)'
        match = re.search(pattern, str(purpose_text), re.IGNORECASE)
        
        if match:
            original_price = float(match.group(1))
            new_price = float(match.group(2))
            
            if new_price == 0:
                #logger.warning(f"Split ratio calculation: division by zero for '{purpose_text}'")
                return None
            
            split_factor = original_price / new_price
            #logger.info(f"Extracted split ratio: Rs {original_price} → Rs {new_price} = {split_factor}x")
            return split_factor
        
        return None
        
    except Exception as e:
        logger.warning(f"Error extracting split ratio from '{purpose_text}': {e}")
        return None


def extract_dividend_value(purpose_text: str) -> Optional[float]:
    """
    Extract dividend value from corporate action description text.
    
    Args:
        purpose_text (str): Text like "Dividend - Rs 2.25 Per Share"
        
    Returns:
        float: Dividend amount per share (e.g., 2.25)
        None: If no dividend pattern found or parse error
        
    Example:
        >>> extract_dividend_value("Dividend - Rs 2.25 Per Share")  # Returns 2.25
        >>> extract_dividend_value("Dividend - Rs 5")  # Returns 5.0
        >>> extract_dividend_value("No dividend")  # Returns None
    """
    try:
        pattern = r'Dividend\s*(?:-|:)?\s*(?:Rs|Re)\s*(\d{1,3}(?:\.\d+)?)'
        match = re.search(pattern, str(purpose_text), re.IGNORECASE)
        
        if match:
            dividend_amount = float(match.group(1))
            #logger.info(f"Extracted dividend value: Rs {dividend_amount}")
            return dividend_amount
        
        return None
        
    except Exception as e:
        logger.warning(f"Error extracting dividend value from '{purpose_text}': {e}")
        return None


def calculate_combined_multiplier(bonus_multiplier: Optional[float], split_multiplier: Optional[float]) -> Optional[float]:
    """
    Calculate combined multiplier from bonus and split ratios.
    
    Args:
        bonus_multiplier (Optional[float]): Bonus ratio multiplier
        split_multiplier (Optional[float]): Split ratio multiplier
        
    Returns:
        float: Combined multiplier if both exist
        None: If either is None
        
    Example:
        >>> calculate_combined_multiplier(1.5, 2.0)  # Returns 3.0
        >>> calculate_combined_multiplier(1.5, None)  # Returns None
    """
    if bonus_multiplier is not None and split_multiplier is not None:
        combined = bonus_multiplier * split_multiplier
        #logger.info(f"Combined multiplier: {bonus_multiplier} × {split_multiplier} = {combined}")
        return combined
    return None


def clean_portfolio(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize and validate portfolio transaction data.
    
    Args:
        df (pd.DataFrame): Raw portfolio data (may have preamble rows, mixed formats)
        
    Returns:
        pd.DataFrame: Cleaned portfolio with columns:
            - Trade Date: Transaction date (datetime)
            - Symbol: Stock symbol (uppercase)
            - ISIN: ISIN code (if available)
            - Trade Type: 'buy' or 'sell' (lowercase)
            - Quantity: Number of shares (int)
            - Price: Transaction price (float)
            
    Raises:
        ValueError: If required columns missing after cleaning
        
    Example:
        >>> cleaned = clean_portfolio(raw_df)
        >>> print(cleaned.dtypes)
    """
    df = df.copy()
    
    header_row = None
    for i in range(min(200, len(df))):
        row_str = str(df.iloc[i]).upper()
        if any(keyword in row_str for keyword in ['SYMBOL', 'ISIN', 'SECURITY NAME']):
            header_row = i
            break
    
    if header_row is not None:
        df.columns = df.iloc[header_row]
        df = df.iloc[header_row + 1:].reset_index(drop=True)
        df = df.dropna(axis=1, how='all')
    
    required_columns = ['Trade Date', 'Symbol', 'Trade Type', 'Quantity', 'Price']
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    
    df['Symbol'] = df['Symbol'].astype(str).str.strip().str.upper()
    df['Trade Type'] = df['Trade Type'].astype(str).str.strip().str.lower().replace({'b': 'buy', 's': 'sell'})
    df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce').astype('Int64')
    df['Price'] = pd.to_numeric(df['Price'], errors='coerce').astype(float)
    df['Trade Date'] = pd.to_datetime(df['Trade Date'], errors='coerce')
    
    df = df.dropna(subset=['Trade Date', 'Symbol', 'Trade Type', 'Quantity'])
    df = df.sort_values('Trade Date').reset_index(drop=True)
    
    logger.info(f"Successfully cleaned portfolio data: {len(df)} transactions")
    return df


def clean_dividends(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize and validate dividend data to unified format with corporate actions.
    
    Args:
        df (pd.DataFrame): Raw dividend data (columns: SYMBOL, COMPANY NAME, PURPOSE, FACE VALUE, EX-DATE, RECORD DATE)
        
    Returns:
        pd.DataFrame: Cleaned dividend with columns:
            - SYMBOL: Stock symbol (uppercase)
            - COMPANY NAME: Company name
            - EX-DATE: Date of dividend event (datetime)
            - RECORD DATE: Record date
            - Dividend: Dividend amount per share (float, 2 decimals)
            - Bonus Ratio: Bonus multiplier if exists
            - Split Ratio: Split multiplier if exists
            - Combined Multiplier: Product of bonus × split if both exist
            
    Raises:
        ValueError: If required columns missing after cleaning
        
    Example:
        >>> cleaned = clean_dividends(raw_df)
        >>> print(cleaned.dtypes)
    """
    df = df.copy()
    
    # Normalize column names
    df.columns = df.columns.str.strip().str.replace(r'\t', '', regex=True)
    logger.info(f"Columns in raw data: {list(df.columns)}")
    
    # Define required columns
    required_columns = ['SYMBOL', 'PURPOSE', 'EX-DATE']
    optional_columns = ['COMPANY NAME', 'RECORD DATE', 'FACE VALUE']
    
    # Check required columns
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    
    # Select required + optional columns that exist
    columns_to_keep = required_columns + [col for col in optional_columns if col in df.columns]
    df = df[columns_to_keep]
    
    # Standardize data types
    df['SYMBOL'] = df['SYMBOL'].astype(str).str.strip().str.upper()
    df['EX-DATE'] = pd.to_datetime(df['EX-DATE'], errors='coerce')
    
    if 'RECORD DATE' in df.columns:
        df['RECORD DATE'] = pd.to_datetime(df['RECORD DATE'], errors='coerce')
    
    # Extract dividend value from PURPOSE column
    df['Dividend'] = df['PURPOSE'].apply(extract_dividend_value)
    
    # Extract corporate action ratios from PURPOSE column
    df['Bonus Ratio'] = df['PURPOSE'].apply(extract_bonus_ratio)
    df['Split Ratio'] = df['PURPOSE'].apply(extract_split_ratio)
    
    # Calculate combined multiplier
    df['Combined Multiplier'] = df.apply(
        lambda row: calculate_combined_multiplier(row['Bonus Ratio'], row['Split Ratio']),
        axis=1
    )
    
    logger.info(f"Processed corporate actions: Extracted Dividend, Bonus Ratio, Split Ratio, Combined Multiplier")
    
    # Drop rows where all critical values are missing
    df = df.dropna(subset=['SYMBOL', 'EX-DATE'])
    
    logger.info(f"Successfully cleaned dividend data: {len(df)} records, columns: {list(df.columns)}")
    return df


def process_nifty_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate 52-week metrics and daily trading indicators for NIFTY data.
    
    Args:
        df (pd.DataFrame): NIFTY data with Date, Open, High, Low, Close, Volume
        
    Returns:
        pd.DataFrame: Processed data with additional columns:
            - 52wkH: 52-week rolling high
            - 52wkL: 52-week rolling low
            - DayR: Day return indicator (1 if close >= prev close, else 0)
            - ToPoint: Absolute points moved from previous day
    """
    df = df.copy()
    
    df['High'] = pd.to_numeric(df['High'], errors='coerce')
    df['Low'] = pd.to_numeric(df['Low'], errors='coerce')
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    #df=df.sort_values('Date').reset_index(drop=True)
    
    WINDOW = 252
    df['52wkH'] = df['Close'].rolling(window=WINDOW, min_periods=1).max()
    df['52wkL'] = df['Close'].rolling(window=WINDOW, min_periods=1).min()
    
    df['PrevClose'] = df['Close'].shift(1)
    df['DayR'] = (df['Close'] >= df['PrevClose']).astype(int)
    df['ToPoint'] = (df['Close'] - df['PrevClose']).abs().round(2)
    df.drop(columns=['PrevClose'], inplace=True)
    
    logger.info("Successfully processed NIFTY data with 52-week metrics and daily indicators")
    return df



def load_dividends(csv_path: str, base_path: str = "data/raw") -> pd.DataFrame:
    """
    Load dividend data from CSV file with file existence validation.
    
    Args:
        csv_path (str): Path to dividend CSV file (e.g., "Dividend-data.csv")
        base_path (str): Base directory path (default: "data/raw")
        
    Returns:
        pd.DataFrame: Dividend data with columns:
            - Symbol: Stock symbol
            - Event Date / Ex Date / Final Date: Date of dividend event
            - Dividend: Dividend amount per share
            
    Raises:
        FileNotFoundError: If dividend file does not exist
        ValueError: If file cannot be read as CSV
        
    Example:
        >>> div_df = load_dividends("Dividend-data.csv")
        >>> print(div_df.head())
    """
    # Convert path string to Path object
    file_path = Path(base_path) / csv_path
    
    # Check if file exists
    if not file_path.exists():
        error_msg = f"Dividend file not found: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    try:
        # Read CSV file
        df = pd.read_csv(file_path)
        logger.info(f"Successfully loaded dividend data from {file_path}")
        logger.info(f"Loaded {len(df)} dividend records with columns: {list(df.columns)}")
        
        df = clean_dividends(df)
        return df
        
    except pd.errors.ParserError as e:
        error_msg = f"Error parsing dividend CSV file: {e}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    except Exception as e:
        error_msg = f"Error loading dividend file: {e}"
        logger.error(error_msg)
        raise


def load_sector(csv_path: str, base_path: str = "data/raw") -> pd.DataFrame:
    """
    Load sector/industry mapping data from CSV file.
    
    Args:
        csv_path (str): Path to sector mapping CSV (e.g., "clean_z_trans_sector.csv")
        base_path (str): Base directory path (default: "data/raw")
        
    Returns:
        pd.DataFrame: Sector mapping with columns:
            - Symbol: Stock symbol (uppercase, no suffix like -E/-EQ)
            - Sector: Sector name (e.g., "Energy", "IT")
            - Industry: Industry name (e.g., "Oil & Gas", "Software")
            
    Raises:
        FileNotFoundError: If sector file does not exist
        ValueError: If file cannot be read as CSV
        
    Example:
        >>> sector_df = load_sector("clean_z_trans_sector.csv")
        >>> print(sector_df.head())
    """
    # Convert path string to Path object
    file_path = Path(base_path) / csv_path
    
    # Check if file exists
    if not file_path.exists():
        error_msg = f"Sector file not found: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    try:
        # Read CSV file
        df = pd.read_csv(file_path)
        logger.info(f"Successfully loaded sector data from {file_path}")
        logger.info(f"Loaded {len(df)} sector records with columns: {list(df.columns)}")
        
        # Validate required columns
        required_columns = ['Symbol', 'Industry']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            logger.warning(f"Missing expected columns: {missing_columns}")
        
        # Standardize symbol to uppercase
        if 'Symbol' in df.columns:
            df['Symbol'] = df['Symbol'].str.upper().str.strip()
            # Remove common suffixes
            df['Symbol'] = df['Symbol'].str.replace(r'-E$|-EQ$', '', regex=True)
        
        # Remove duplicates, keeping first occurrence
        df = df.drop_duplicates(subset=['Symbol'], keep='first')
        
        return df
        
    except pd.errors.ParserError as e:
        error_msg = f"Error parsing sector CSV file: {e}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    except Exception as e:
        error_msg = f"Error loading sector file: {e}"
        logger.error(error_msg)
        raise


def load_nifty(csv_path: str, base_path: str = "data/raw") -> pd.DataFrame:
    """
    Load NIFTY index data from CSV file.
    
    Args:
        csv_path (str): Path to NIFTY CSV file (e.g., "nifty.csv")
        base_path (str): Base directory path (default: "data/raw")
        
    Returns:
        pd.DataFrame: NIFTY data with columns:
            - Date: Date of the index value
            - Open: Opening price
            - High: Highest price
            - Low: Lowest price
            - Close: Closing price
            - Volume: Trading volume
            
    Raises:
        FileNotFoundError: If NIFTY file does not exist
        ValueError: If file cannot be read as CSV
        
    Example:
        >>> nifty_df = load_nifty("nifty.csv")
        >>> print(nifty_df.head())
    """
    # Convert path string to Path object
    file_path = Path(base_path) / csv_path
    
    # Check if file exists
    if not file_path.exists():
        error_msg = f"NIFTY file not found: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    try:
        # Read CSV file
        df = pd.read_csv(file_path)
        logger.info(f"Successfully loaded NIFTY data from {file_path}")
        logger.info(f"Loaded {len(df)} NIFTY records with columns: {list(df.columns)}")
        
        # Validate required columns
        required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            logger.warning(f"Missing expected columns: {missing_columns}")
        
        # Convert Date column to datetime
        if 'Date' in df.columns:
            try:
                df['Date'] = pd.to_datetime(df['Date'], dayfirst=True)
                logger.info("Successfully converted Date column to datetime")
            except Exception as e:
                logger.warning(f"Could not convert Date to datetime: {e}")
        
        # Convert numeric columns
        numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in numeric_cols:
            if col in df.columns:
                try:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                except Exception as e:
                    logger.warning(f"Could not convert {col} to numeric: {e}")
        
        # Sort by date
        if 'Date' in df.columns:

            df = df.sort_values('Date').reset_index(drop=True)
        
        df = process_nifty_data(df)
        
        return df
        
    except pd.errors.ParserError as e:
        error_msg = f"Error parsing NIFTY CSV file: {e}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    except Exception as e:
        error_msg = f"Error loading NIFTY file: {e}"
        logger.error(error_msg)
        raise


def load_all_data(
    dividend_file: str = "Corporate-Action.csv.csv",
    sector_file: str = "clean_z_trans_sector.csv",
    nifty_file: str = "nifty.csv",
    base_path: str = "data/raw"
) -> tuple:
    """
    Load all required data files at once.
    
    Args:
        dividend_file (str): Dividend CSV filename
        sector_file (str): Sector CSV filename
        nifty_file (str): NIFTY CSV filename
        base_path (str): Base directory path
        
    Returns:
        tuple: (dividend_df, sector_df, nifty_df)
        
    Raises:
        FileNotFoundError: If any file does not exist
        ValueError: If any file cannot be read
        
    Example:
        >>> dividends, sectors, nifty = load_all_data()
        >>> print(f"Loaded {len(dividends)} dividend records")
        >>> print(f"Loaded {len(sectors)} sector records")
        >>> print(f"Loaded {len(nifty)} NIFTY records")
    """
    logger.info("Loading all data files...")
    
    try:
        div_df = load_dividends(dividend_file, base_path)
        sect_df = load_sector(sector_file, base_path)
        nifty_df = load_nifty(nifty_file, base_path)
        
        logger.info("Successfully loaded all data files")
        return div_df, sect_df, nifty_df
        
    except FileNotFoundError as e:
        logger.error(f"File loading failed: {e}")
        raise
    except Exception as e:
        logger.error(f"Error loading data files: {e}")
        raise


def process_portfolio_by_symbol(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize raw portfolio transactions and sort by Symbol and Trade Date.

    Args:
        df (pd.DataFrame): Raw portfolio transactions with columns:
            Trade Date, Symbol, Quantity, Price, Trade Type

    Returns:
        pd.DataFrame: Cleaned copy sorted by ['Symbol', 'Trade Date'], index reset

    Raises:
        ValueError: If any required column is missing
    """
    required = ["Trade Date", "Symbol", "Quantity", "Price", "Trade Type"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.copy()
    df["Trade Date"] = pd.to_datetime(df["Trade Date"], errors="coerce")
    df = df.dropna(subset=["Trade Date"])

    df["Symbol"] = df["Symbol"].astype(str).str.strip().str.upper()
    df["Trade Type"] = df["Trade Type"].astype(str).str.strip().str.lower()
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0).astype(int)
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce").fillna(0.0)

    df = df.sort_values(["Symbol", "Trade Date"]).reset_index(drop=True)
    logger.info(f"process_portfolio_by_symbol: {len(df)} rows after cleaning")
    return df


def portfolio_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate portfolio transactions into a monthly summary per symbol.

    Args:
        df (pd.DataFrame): Portfolio transactions with columns:
            Trade Date, Symbol, Quantity, Price

    Returns:
        pd.DataFrame: Columns — Symbol, Year, Month, Month_Year, Month_Name,
            Total_Summation, Total_Quantity, Avg_Price, Transaction_Count

    Raises:
        ValueError: If any required column is missing
    """
    required = ["Trade Date", "Symbol", "Quantity", "Price"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.copy()
    df["Trade Date"] = pd.to_datetime(df["Trade Date"], errors="coerce")
    df = df.dropna(subset=["Trade Date"])
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0)
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce").fillna(0.0)
    df["_TradeValue"] = df["Quantity"] * df["Price"]
    df["_Year"] = df["Trade Date"].dt.year
    df["_Month"] = df["Trade Date"].dt.month

    grouped = (
        df.groupby(["Symbol", "_Year", "_Month"])
        .agg(
            Total_Summation=("_TradeValue", "sum"),
            Total_Quantity=("Quantity", "sum"),
            Avg_Price=("Price", "mean"),
            Transaction_Count=("Price", "count"),
        )
        .reset_index()
        .rename(columns={"_Year": "Year", "_Month": "Month"})
    )

    grouped["Month_Year"] = pd.to_datetime(
        grouped[["Year", "Month"]].assign(day=1)
    ).dt.strftime("%b-%Y")
    grouped["Month_Name"] = pd.to_datetime(
        grouped[["Year", "Month"]].assign(day=1)
    ).dt.strftime("%B")

    col_order = [
        "Symbol", "Year", "Month", "Month_Year", "Month_Name",
        "Total_Summation", "Total_Quantity", "Avg_Price", "Transaction_Count",
    ]
    logger.info(f"portfolio_monthly_summary: {len(grouped)} month-symbol rows")
    return grouped[col_order]


@staticmethod
def validate_data_files(base_path: str = "data/raw") -> dict:
    """
    Check which data files exist in the base path.
    
    Args:
        base_path (str): Base directory path
        
    Returns:
        dict: Status of each expected file
        
    Example:
        >>> status = validate_data_files()
        >>> print(status)
        {'Dividend-data.csv': True, 'clean_z_trans_sector.csv': False, ...}
    """
    expected_files = [
        "Dividend-data.csv",
        "clean_z_trans_sector.csv",
        "nifty.csv"
    ]
    
    base = Path(base_path)
    status = {}
    
    for filename in expected_files:
        file_path = base / filename
        status[filename] = file_path.exists()
        
        if file_path.exists():
            logger.info(f"✓ Found: {filename}")
        else:
            logger.warning(f"✗ Missing: {filename}")
    
    return status
