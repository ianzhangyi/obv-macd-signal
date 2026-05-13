"""
Fetch US stock price and volume data (e.g. via yfinance).
"""
import pandas as pd
import yfinance as yf


def get_stock_data(
    symbol: str,
    start: str | None = None,
    end: str | None = None,
    period: str | None = "1y",
    interval: str = "1d",
) -> pd.DataFrame:
    """
    Download OHLCV data for a US stock.
    """
    ticker = yf.Ticker(symbol)
    if start is not None:
        df = ticker.history(start=start, end=end, interval=interval, auto_adjust=True)
    else:
        df = ticker.history(period=period or "1y", end=end, interval=interval, auto_adjust=True)
    if df.empty:
        raise ValueError(f"No data returned for {symbol}")
    return df
