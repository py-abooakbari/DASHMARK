"""
Charting module for stock analysis visualization.

This module provides functions to create professional financial charts
using Plotly for interactive and publication-quality visualizations.
"""

import logging
from typing import Optional

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Configure logger for this module
logger = logging.getLogger(__name__)

# Professional financial color scheme
COLOR_SCHEME = {
    "close": "#1f77b4",      # Blue
    "ma20": "#ff7f0e",       # Orange
    "ma50": "#2ca02c",       # Green
    "ma200": "#d62728",      # Red
    "volume": "#9467bd",     # Purple
    "volume_up": "#1f77b4",  # Blue for up days
    "volume_down": "#d62728",  # Red for down days
    "grid": "#e0e0e0",       # Light gray
}


def plot_price_with_ma(
    df: pd.DataFrame,
    title: str = "Stock Price with Moving Averages",
    height: int = 600,
) -> go.Figure:
    """
    Create an interactive price chart with moving averages overlay.

    Generates a professional candlestick or line chart showing closing price
    with overlaid moving average lines (MA20, MA50, MA200 if available).
    Uses Plotly for interactive exploration.

    Args:
        df: Stock data dataframe with columns: Date (index), Close, and optional
            MA20, MA50, MA200 columns.
        title: Chart title (default: "Stock Price with Moving Averages").
        height: Chart height in pixels (default: 600).

    Returns:
        Plotly Figure object that can be displayed in Streamlit or saved.

    Raises:
        ValueError: If required columns (Close) not found in dataframe.
        TypeError: If dataframe index is not datetime.

    Example:
        >>> df = pd.DataFrame({
        ...     'Close': [100, 101, 102],
        ...     'MA20': [100, 100.5, 101]
        ... }, index=pd.date_range('2023-01-01', periods=3))
        >>> fig = plot_price_with_ma(df)
        >>> fig.show()
    """
    # Validate inputs
    if "Close" not in df.columns:
        logger.error("'Close' column not found in dataframe")
        raise ValueError("Dataframe must contain a 'Close' column")

    if not isinstance(df.index, pd.DatetimeIndex):
        logger.error(
            f"Dataframe index must be DatetimeIndex, got {type(df.index)}"
        )
        raise TypeError("Dataframe index must be datetime")

    logger.info(f"Creating price chart with {len(df)} data points")

    try:
        # Create figure
        fig = go.Figure()

        # Add closing price line
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["Close"],
                mode="lines",
                name="Close Price",
                line=dict(color=COLOR_SCHEME["close"], width=2),
                hovertemplate="<b>Date: %{x|%Y-%m-%d}</b><br>"
                              "Close: $%{y:.2f}<extra></extra>",
            )
        )

        # Add moving averages if available
        moving_averages = [
            ("MA20", COLOR_SCHEME["ma20"]),
            ("MA50", COLOR_SCHEME["ma50"]),
            ("MA200", COLOR_SCHEME["ma200"]),
        ]

        for ma_col, color in moving_averages:
            if ma_col in df.columns:
                fig.add_trace(
                    go.Scatter(
                        x=df.index,
                        y=df[ma_col],
                        mode="lines",
                        name=ma_col,
                        line=dict(color=color, width=2, dash="dash"),
                        hovertemplate="<b>Date: %{x|%Y-%m-%d}</b><br>"
                                      f"{ma_col}: $%{{y:.2f}}<extra></extra>",
                    )
                )
                logger.debug(f"Added {ma_col} to chart")

        # Update layout for professional appearance
        fig.update_layout(
            title=dict(
                text=title,
                font=dict(size=18, color="#1f1f1f"),
                x=0.5,
                xanchor="center",
            ),
            xaxis=dict(
                title="Date",
                gridcolor=COLOR_SCHEME["grid"],
                gridwidth=1,
                showgrid=True,
            ),
            yaxis=dict(
                title="Price ($)",
                gridcolor=COLOR_SCHEME["grid"],
                gridwidth=1,
                showgrid=True,
            ),
            hovermode="x unified",
            height=height,
            template="plotly_white",
            margin=dict(l=60, r=40, t=80, b=60),
            font=dict(family="Arial, sans-serif", size=12),
        )

        logger.info("Price chart created successfully")
        return fig

    except Exception as e:
        logger.error(f"Error creating price chart: {e}")
        raise


def plot_volume(
    df: pd.DataFrame,
    title: str = "Trading Volume",
    height: int = 300,
) -> go.Figure:
    """
    Create an interactive volume bar chart.

    Generates a professional bar chart showing trading volume. Bars are colored
    based on whether the price went up (blue) or down (red) from the previous day.

    Args:
        df: Stock data dataframe with columns: Date (index), Close, Volume.
        title: Chart title (default: "Trading Volume").
        height: Chart height in pixels (default: 300).

    Returns:
        Plotly Figure object that can be displayed in Streamlit or saved.

    Raises:
        ValueError: If required columns (Volume, Close) not found.
        TypeError: If dataframe index is not datetime.

    Example:
        >>> df = pd.DataFrame({
        ...     'Close': [100, 101, 99],
        ...     'Volume': [1000000, 1200000, 900000]
        ... }, index=pd.date_range('2023-01-01', periods=3))
        >>> fig = plot_volume(df)
        >>> fig.show()
    """
    # Validate inputs
    if "Volume" not in df.columns:
        logger.error("'Volume' column not found in dataframe")
        raise ValueError("Dataframe must contain a 'Volume' column")

    if "Close" not in df.columns:
        logger.error("'Close' column not found in dataframe")
        raise ValueError("Dataframe must contain a 'Close' column")

    if not isinstance(df.index, pd.DatetimeIndex):
        logger.error(
            f"Dataframe index must be DatetimeIndex, got {type(df.index)}"
        )
        raise TypeError("Dataframe index must be datetime")

    logger.info(f"Creating volume chart with {len(df)} data points")

    try:
        # Determine color based on price direction
        colors = []
        for i in range(len(df)):
            if i == 0:
                # First bar is neutral (no previous price)
                colors.append(COLOR_SCHEME["volume"])
            else:
                # Up day: blue, Down day: red
                if df["Close"].iloc[i] >= df["Close"].iloc[i - 1]:
                    colors.append(COLOR_SCHEME["volume_up"])
                else:
                    colors.append(COLOR_SCHEME["volume_down"])

        # Create figure
        fig = go.Figure()

        # Add volume bars
        fig.add_trace(
            go.Bar(
                x=df.index,
                y=df["Volume"],
                name="Volume",
                marker=dict(color=colors),
                hovertemplate="<b>Date: %{x|%Y-%m-%d}</b><br>"
                              "Volume: %{y:,.0f}<extra></extra>",
            )
        )

        # Update layout
        fig.update_layout(
            title=dict(
                text=title,
                font=dict(size=16, color="#1f1f1f"),
                x=0.5,
                xanchor="center",
            ),
            xaxis=dict(
                title="Date",
                gridcolor=COLOR_SCHEME["grid"],
                gridwidth=1,
                showgrid=True,
            ),
            yaxis=dict(
                title="Volume",
                gridcolor=COLOR_SCHEME["grid"],
                gridwidth=1,
                showgrid=True,
            ),
            hovermode="x",
            height=height,
            template="plotly_white",
            margin=dict(l=60, r=40, t=70, b=50),
            font=dict(family="Arial, sans-serif", size=12),
            showlegend=False,
        )

        logger.info("Volume chart created successfully")
        return fig

    except Exception as e:
        logger.error(f"Error creating volume chart: {e}")
        raise


def plot_price_volume_combo(
    df: pd.DataFrame,
    ticker: str = "Stock",
    height: int = 800,
) -> go.Figure:
    """
    Create a combined chart with price and volume in subplots.

    Generates a professional two-panel chart with price data on top and
    volume on the bottom, sharing the x-axis for easy comparison.

    Args:
        df: Stock data dataframe with columns: Date (index), Close, Volume,
            and optional MA20, MA50 columns.
        ticker: Ticker symbol for chart title (default: "Stock").
        height: Chart height in pixels (default: 800).

    Returns:
        Plotly Figure object with subplots.

    Raises:
        ValueError: If required columns not found.
        TypeError: If dataframe index is not datetime.

    Example:
        >>> df = pd.DataFrame({
        ...     'Close': [100, 101, 102],
        ...     'Volume': [1000000, 1200000, 900000]
        ... }, index=pd.date_range('2023-01-01', periods=3))
        >>> fig = plot_price_volume_combo(df, ticker='AAPL')
        >>> fig.show()
    """
    # Validate inputs
    required_cols = {"Close", "Volume"}
    if not required_cols.issubset(df.columns):
        logger.error(f"Missing required columns: {required_cols}")
        raise ValueError(
            f"Dataframe must contain columns: {required_cols}"
        )

    if not isinstance(df.index, pd.DatetimeIndex):
        logger.error("Dataframe index must be datetime")
        raise TypeError("Dataframe index must be datetime")

    logger.info(f"Creating combo chart for {ticker}")

    try:
        # Create subplots
        fig = make_subplots(
            rows=2,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.08,
            row_heights=[0.7, 0.3],
            subplot_titles=(f"{ticker} - Price with MA", "Volume"),
        )

        # Add closing price (top panel)
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["Close"],
                mode="lines",
                name="Close Price",
                line=dict(color=COLOR_SCHEME["close"], width=2),
                hovertemplate="<b>Date: %{x|%Y-%m-%d}</b><br>"
                              "Close: $%{y:.2f}<extra></extra>",
            ),
            row=1,
            col=1,
        )

        # Add moving averages if available
        for ma_col, color in [
            ("MA20", COLOR_SCHEME["ma20"]),
            ("MA50", COLOR_SCHEME["ma50"]),
        ]:
            if ma_col in df.columns:
                fig.add_trace(
                    go.Scatter(
                        x=df.index,
                        y=df[ma_col],
                        mode="lines",
                        name=ma_col,
                        line=dict(color=color, width=2, dash="dash"),
                        hovertemplate="<b>Date: %{x|%Y-%m-%d}</b><br>"
                                      f"{ma_col}: $%{{y:.2f}}<extra></extra>",
                    ),
                    row=1,
                    col=1,
                )

        # Determine colors for volume bars
        colors = []
        for i in range(len(df)):
            if i == 0:
                colors.append(COLOR_SCHEME["volume"])
            else:
                if df["Close"].iloc[i] >= df["Close"].iloc[i - 1]:
                    colors.append(COLOR_SCHEME["volume_up"])
                else:
                    colors.append(COLOR_SCHEME["volume_down"])

        # Add volume bars (bottom panel)
        fig.add_trace(
            go.Bar(
                x=df.index,
                y=df["Volume"],
                name="Volume",
                marker=dict(color=colors),
                hovertemplate="<b>Date: %{x|%Y-%m-%d}</b><br>"
                              "Volume: %{y:,.0f}<extra></extra>",
                showlegend=False,
            ),
            row=2,
            col=1,
        )

        # Update x-axis
        fig.update_xaxes(
            title_text="Date",
            gridcolor=COLOR_SCHEME["grid"],
            showgrid=True,
            row=2,
            col=1,
        )

        # Update y-axes
        fig.update_yaxes(
            title_text="Price ($)",
            gridcolor=COLOR_SCHEME["grid"],
            showgrid=True,
            row=1,
            col=1,
        )
        fig.update_yaxes(
            title_text="Volume",
            gridcolor=COLOR_SCHEME["grid"],
            showgrid=True,
            row=2,
            col=1,
        )

        # Update layout
        fig.update_layout(
            title=dict(
                text=f"{ticker} - Price and Volume Analysis",
                font=dict(size=18, color="#1f1f1f"),
                x=0.5,
                xanchor="center",
            ),
            hovermode="x unified",
            height=height,
            template="plotly_white",
            margin=dict(l=60, r=40, t=100, b=60),
            font=dict(family="Arial, sans-serif", size=12),
        )

        logger.info("Combo chart created successfully")
        return fig

    except Exception as e:
        logger.error(f"Error creating combo chart: {e}")
        raise
