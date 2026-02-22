"""
Technical indicators module for stock analysis.

This module provides functions to calculate various technical indicators
such as moving averages, daily returns, and volatility. All functions
maintain immutability by returning copies of input data.
"""

import logging
from typing import Optional

import numpy as np
import pandas as pd

# Configure logger for this module
logger = logging.getLogger(__name__)


def add_moving_averages(
    df: pd.DataFrame,
    windows: list[int],
) -> pd.DataFrame:
    """
    Add simple moving averages (SMA) to a stock data dataframe.

    Calculates and appends simple moving average columns for specified window
    sizes. The original dataframe is not modified; a copy is returned with new
    MA columns.

    Args:
        df: Stock data dataframe with 'Close' column.
        windows: List of window sizes for moving averages (e.g., [20, 50, 200]).

    Returns:
        DataFrame with original columns plus new 'MA{window}' columns.
        The new columns contain NaN values for the first (window - 1) rows.

    Raises:
        ValueError: If 'Close' column not found or windows contains invalid values.
        TypeError: If windows is not a list or contains non-integer values.

    Example:
        >>> df = pd.DataFrame({'Close': [100, 101, 102, 103, 104]})
        >>> result = add_moving_averages(df, [2, 3])
        >>> print(result.columns)
        Index(['Close', 'MA2', 'MA3'], dtype='object')
    """
    # Validate inputs
    if not isinstance(windows, list):
        logger.error(f"windows parameter must be a list, got {type(windows)}")
        raise TypeError("windows parameter must be a list of integers")

    if "Close" not in df.columns:
        logger.error("'Close' column not found in dataframe")
        raise ValueError("Dataframe must contain a 'Close' column")

    # Validate window values
    for window in windows:
        if not isinstance(window, int):
            logger.error(f"Window size must be integer, got {type(window)}")
            raise TypeError("All window sizes must be integers")
        if window < 1:
            logger.error(f"Window size must be positive, got {window}")
            raise ValueError("Window sizes must be positive integers")

    # Create a copy to avoid mutating the original dataframe
    result_df = df.copy()

    logger.info(f"Calculating moving averages with windows: {windows}")

    try:
        for window in windows:
            ma_column = f"MA{window}"
            result_df[ma_column] = result_df["Close"].rolling(
                window=window,
                min_periods=1,
            ).mean()

            # Log the number of NaN values (expected for first window-1 rows)
            nan_count = result_df[ma_column].isna().sum()
            logger.debug(
                f"Calculated {ma_column}: {nan_count} NaN values in {len(result_df)} rows"
            )

        logger.info(f"Successfully added {len(windows)} moving averages")
        return result_df

    except Exception as e:
        logger.error(f"Error calculating moving averages: {e}")
        raise


def calculate_daily_returns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate daily returns as percentage change from close prices.

    Computes the percentage change in closing price from the previous day
    for each row. The first row will have NaN as there is no previous price.
    The original dataframe is not modified.

    Args:
        df: Stock data dataframe with 'Close' column.

    Returns:
        DataFrame with original columns plus a 'Daily_Return' column
        containing daily percentage returns (0.01 = 1%).

    Raises:
        ValueError: If 'Close' column not found.

    Example:
        >>> df = pd.DataFrame({'Close': [100, 101, 99]})
        >>> result = calculate_daily_returns(df)
        >>> print(result['Daily_Return'].tolist())
        [nan, 0.009999..., -0.019801...]
    """
    # Validate input
    if "Close" not in df.columns:
        logger.error("'Close' column not found in dataframe")
        raise ValueError("Dataframe must contain a 'Close' column")

    # Create a copy to avoid mutating the original dataframe
    result_df = df.copy()

    logger.info("Calculating daily returns")

    try:
        # Calculate percentage change
        result_df["Daily_Return"] = result_df["Close"].pct_change()

        nan_count = result_df["Daily_Return"].isna().sum()
        mean_return = result_df["Daily_Return"].mean()
        logger.info(
            f"Daily returns calculated: mean={mean_return:.6f}, "
            f"NaN count={nan_count}"
        )

        return result_df

    except Exception as e:
        logger.error(f"Error calculating daily returns: {e}")
        raise


def calculate_volatility(
    df: pd.DataFrame,
    window: int = 20,
) -> pd.Series:
    """
    Calculate rolling volatility based on daily returns.

    Computes the rolling standard deviation of daily returns over a specified
    window period. Volatility is a measure of price variability and is commonly
    used to assess risk.

    Args:
        df: Stock data dataframe with 'Close' column.
        window: Rolling window size for volatility calculation (default: 20 days).

    Returns:
        Series with rolling volatility values. Index matches input dataframe.
        First (window - 1) values will be NaN due to insufficient data.

    Raises:
        ValueError: If 'Close' column not found or window is invalid.

    Example:
        >>> df = pd.DataFrame({'Close': [100, 101, 102, 103, 104, 105]})
        >>> vol = calculate_volatility(df, window=3)
        >>> print(vol.name)
        Volatility_20
    """
    # Validate inputs
    if "Close" not in df.columns:
        logger.error("'Close' column not found in dataframe")
        raise ValueError("Dataframe must contain a 'Close' column")

    if not isinstance(window, int):
        logger.error(f"Window must be integer, got {type(window)}")
        raise TypeError("Window parameter must be an integer")

    if window < 1:
        logger.error(f"Window must be positive, got {window}")
        raise ValueError("Window must be a positive integer")

    if window > len(df):
        logger.warning(
            f"Window size ({window}) exceeds dataframe length ({len(df)})"
        )

    logger.info(f"Calculating volatility with window={window}")

    try:
        # Calculate daily returns first
        daily_returns = df["Close"].pct_change()

        # Calculate rolling standard deviation
        volatility = daily_returns.rolling(window=window, min_periods=1).std()

        # Rename for clarity
        volatility.name = f"Volatility_{window}"

        volatility_values = volatility.dropna()
        if len(volatility_values) > 0:
            mean_vol = volatility_values.mean()
            logger.info(
                f"Volatility calculated: mean={mean_vol:.6f}, "
                f"window={window}"
            )

        return volatility

    except Exception as e:
        logger.error(f"Error calculating volatility: {e}")
        raise


def add_rsi(
    df: pd.DataFrame,
    window: int = 14,
) -> pd.DataFrame:
    """
    Add Relative Strength Index (RSI) technical indicator.

    RSI is a momentum oscillator that measures the magnitude of recent price
    changes to evaluate overbought or oversold conditions. Values range from
    0 to 100, where >70 is typically overbought and <30 is oversold.

    Args:
        df: Stock data dataframe with 'Close' column.
        window: Period for RSI calculation (default: 14).

    Returns:
        DataFrame with original columns plus 'RSI' column.

    Raises:
        ValueError: If 'Close' column not found or window is invalid.

    Example:
        >>> df = pd.DataFrame({'Close': [100, 101, 102, 99, 98]})
        >>> result = add_rsi(df, window=3)
        >>> print(result['RSI'].tolist())
    """
    if "Close" not in df.columns:
        logger.error("'Close' column not found in dataframe")
        raise ValueError("Dataframe must contain a 'Close' column")

    if not isinstance(window, int) or window < 1:
        logger.error(f"Window must be positive integer, got {window}")
        raise ValueError("Window must be a positive integer")

    result_df = df.copy()

    logger.info(f"Calculating RSI with window={window}")

    try:
        # Calculate price changes
        delta = result_df["Close"].diff()

        # Separate gains and losses
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        # Calculate average gain and loss
        avg_gain = gain.rolling(window=window, min_periods=1).mean()
        avg_loss = loss.rolling(window=window, min_periods=1).mean()

        # Calculate RS (Relative Strength)
        rs = avg_gain / avg_loss.replace(0, 1e-10)  # Avoid division by zero

        # Calculate RSI
        result_df["RSI"] = 100 - (100 / (1 + rs))

        logger.info("RSI calculated successfully")
        return result_df

    except Exception as e:
        logger.error(f"Error calculating RSI: {e}")
        raise
