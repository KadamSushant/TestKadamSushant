# - Function Documentation for file cleanup 

Complete function reference for the File Analysis notebook. Use this for understanding logic, refactoring, or generating new code.

---

## 1. Data Cleaning Functions

This script processes NIFTY market data to calculate 52-week highs/lows and daily trading metrics.

## 1.1 Code

```python
# Load CSV
df1 = pd.read_csv("niftynew2.csv")

# Convert Date to datetime
df1['Date'] = pd.to_datetime(df1['Date'], dayfirst=True)

**Convert CLose , high , low  column as float  **
- Convert Column 'High' , 'Low' , 'Close' column as  float 


# Sort by date (important for rolling)
df1 = df1.sort_values('Date')

# Define window for 52 weeks (approx. 252 trading days)
WINDOW = 252

# Calculate rolling 52 Week High & Low based on Close price
df1['52wkH'] = df1['Close'].rolling(window=WINDOW, min_periods=1).max()
df1['52wkL'] = df1['Close'].rolling(window=WINDOW, min_periods=1).min()

# --- New Columns ---

# Previous day Close
df1['PrevClose'] = df1['Close'].shift(1)

# DayR = 0 if today's close < previous close else 1
df1['DayR'] = (df1['Close'] >= df1['PrevClose']).astype(int)

# ToPoint = absolute difference between today close and previous close
df1['ToPoint'] = (df1['Close'] - df1['PrevClose']).abs().round(2)

# Drop helper column if not needed
df1.drop(columns=['PrevClose'], inplace=True)
```

## Variables Created

| Variable | Description |
|----------|-------------|
| `df1` | Main DataFrame loaded from CSV |
| `WINDOW` | Rolling window size (252 trading days ≈ 52 weeks) |
| `52wkH` | 52-week high (rolling maximum of Close price) |
| `52wkL` | 52-week low (rolling minimum of Close price) |
| `DayR` | Day Return indicator (1 if close ≥ prev close, else 0) |
| `ToPoint` | Absolute points moved from previous day |

## Steps

1. Load NIFTY market data from CSV
2. Convert Date column to datetime format
3. Convert CLose , high , low  column as float 
4. Sort by date for time-series operations
5. Calculate rolling 52-week highs and lows
6. Calculate daily return direction
7. Calculate absolute point movement
8. Clean up temporary columns