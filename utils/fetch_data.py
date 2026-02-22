"""
Data fetching module for stock market analysis.

Provides helper functions to fetch historical OHLCV data from Yahoo Finance
via yfinance, with input validation and clear custom exceptions.
"""

import logging
import time
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)


class InvalidTickerError(Exception):
    """Raised when an invalid or non-existent ticker symbol is provided."""
    pass


class DataFetchError(Exception):
    """Raised when data fetching fails due to network or API issues."""
    pass


def get_stock_data(ticker: str, start: str, end: str) -> pd.DataFrame:
    """
    Fetch historical OHLCV data for a given ticker symbol.

    Args:
        ticker: Stock ticker symbol (e.g., "AAPL").
        start: Start date in "YYYY-MM-DD" format.
        end: End date in "YYYY-MM-DD" format (inclusive).

    Returns:
        DataFrame: OHLCV data indexed by date.

    Raises:
        InvalidTickerError: If ticker is invalid or returns no data.
        DataFetchError: If fetching fails due to network/API issues.
        ValueError: If input validation fails.
    """
    if not isinstance(ticker, str) or not ticker.strip():
        logger.error("Empty or invalid ticker provided")
        raise ValueError("Ticker must be a non-empty string")

    ticker = ticker.strip().upper()

    # Validate dates
    try:
        start_dt = datetime.strptime(start, "%Y-%m-%d")
        end_dt = datetime.strptime(end, "%Y-%m-%d")
    except Exception as e:
        logger.error("Invalid date format: %s", e)
        raise ValueError("Dates must be in 'YYYY-MM-DD' format") from e

    if end_dt < start_dt:
        logger.error("End date is before start date")
        raise ValueError("End date must be after start date")

    # Make end inclusive for yfinance (its end is exclusive)
    yf_end = (end_dt + timedelta(days=1)).strftime("%Y-%m-%d")
    logger.info("Fetching %s from %s to %s", ticker, start, end)

    df = None

    # Try yf.download with retries
    for attempt in range(1, 4):
        try:
            logger.debug("Download attempt %d for %s", attempt, ticker)
            df = yf.download(
                ticker,
                start=start,
                end=yf_end,
                progress=False,
                threads=False
            )
            
            # Check if we got data
            if df is not None and not df.empty and len(df) > 0:
                logger.debug("Download successful for %s", ticker)
                break
            else:
                logger.debug("Download returned empty for %s (attempt %d)", ticker, attempt)
                time.sleep(0.5 * attempt)
                df = None
        except Exception as e:
            logger.warning("Download failed for %s (attempt %d): %s", ticker, attempt, e)
            time.sleep(0.5 * attempt)
            df = None

    # Fallback to Ticker.history if yf.download failed
    if df is None or df.empty:
        try:
            logger.debug("Trying Ticker.history fallback for %s", ticker)
            ticker_obj = yf.Ticker(ticker)
            df = ticker_obj.history(
                start=start,
                end=yf_end,
                auto_adjust=False,
                actions=False
            )
        except Exception as e:
            logger.warning("Ticker.history failed for %s: %s", ticker, e)
            df = None

    # Validate we have data
    if df is None or df.empty:
        logger.error("No data for %s", ticker)
        raise InvalidTickerError(f"No data found for ticker '{ticker}'")

    # Debug: log raw columns
    logger.debug("Raw columns from yfinance: %s", df.columns.tolist())
    logger.debug("Column index type: %s", type(df.columns))

    # Handle MultiIndex columns (from multi-symbol downloads)
    if isinstance(df.columns, pd.MultiIndex):
        logger.debug("MultiIndex detected, extracting level 0")
        try:
            # For yfinance multi-ticker: columns are (PriceName, Ticker)
            # We want the PriceName (level 0)
            df.columns = df.columns.get_level_values(0)
        except Exception as e:
            logger.error("Failed to flatten MultiIndex: %s", e)
            # Fallback: use string representation
            df.columns = [str(c[0]) if isinstance(c, tuple) else str(c) for c in df.columns]

    # Normalize column names: strip and standardize
    df.columns = [str(c).strip() for c in df.columns]
    logger.debug("Columns after normalization: %s", df.columns.tolist())

    # Map common variations to standard names
    col_map = {
        "Adj Close": "Close",  # Use Adj Close if Close is missing
        "Adj close": "Close",
    }
    for old, new in col_map.items():
        if old in df.columns and new not in df.columns:
            df[new] = df[old]

    # Check for required columns
    required = {"Open", "High", "Low", "Close", "Volume"}
    present = set(df.columns)
    missing = required - present
    
    if missing:
        logger.error("Missing columns for %s: %s (present: %s)", ticker, missing, present)
        raise DataFetchError(f"Missing columns for '{ticker}': {missing}")

    # Ensure Close is numeric
    df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
    if df["Close"].isna().all():
        logger.error("All Close values are NaN for %s", ticker)
        raise DataFetchError(f"Invalid data for '{ticker}'")

    logger.info("Fetched %d rows for %s", len(df), ticker)
    return df


def validate_ticker(ticker: str) -> bool:
    """
    Quick validation of a ticker symbol.

    Args:
        ticker: Stock ticker to validate.

    Returns:
        True if valid, False otherwise.
    """
    if not isinstance(ticker, str) or not ticker.strip():
        return False

    ticker = ticker.strip().upper()
    try:
        df = yf.download(ticker, period="1d", progress=False, threads=False)
        if df is not None and not df.empty:
            return True
        
        # Fallback
        ticker_obj = yf.Ticker(ticker)
        df = ticker_obj.history(period="1d", auto_adjust=False, actions=False)
        return df is not None and not df.empty
    except Exception:
        return False
