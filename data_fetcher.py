"""
data_fetcher.py — Step 2: Stock Data Fetch
Fetches OHLCV data from Yahoo Finance using yfinance.
"""

import pandas as pd
import yfinance as yf


def fetch_stock_data(symbol: str, period: str = "6mo") -> pd.DataFrame:
    """
    Download OHLCV data from Yahoo Finance.

    Args:
        symbol: Yahoo Finance ticker (e.g. "RELIANCE.NS", "AAPL")
        period:  Data period — 1mo, 3mo, 6mo, 1y, 2y, 5y, max

    Returns:
        DataFrame with columns: Date, Open, High, Low, Close, Volume
        Empty DataFrame if ticker is invalid.
    """
    data = yf.download(symbol, period=period, progress=False)

    if data.empty:
        return pd.DataFrame()

    # Flatten multi-level columns (yfinance sometimes returns MultiIndex)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data.reset_index(inplace=True)
    return data
