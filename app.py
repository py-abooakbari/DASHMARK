"""
DashMark Stock Analysis Dashboard - Main Application.

A professional Streamlit dashboard for stock market analysis using technical
indicators, interactive charts, and key financial metrics.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, Tuple

import pandas as pd
import streamlit as st

from utils.charts import plot_price_volume_combo, plot_volume
from utils.fetch_data import (
    DataFetchError,
    InvalidTickerError,
    get_stock_data,
    validate_ticker,
)
from utils.indicators import (
    add_moving_averages,
    calculate_daily_returns,
    calculate_volatility,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Streamlit page configuration
st.set_page_config(
    page_title="DashMark - Stock Analysis Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom styling
st.markdown(
    """
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 8px;
        margin: 10px 0;
    }
    .header-title {
        color: #1f77b4;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .subheader {
        color: #555;
        font-size: 1.1rem;
        margin-bottom: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def configure_sidebar() -> Tuple[str, str, str]:
    """
    Configure and render the sidebar inputs.

    Creates the sidebar section with ticker input and date range selection.
    Includes helpful default values and validation hints.

    Returns:
        Tuple of (ticker, start_date, end_date) as strings.

    Example:
        >>> ticker, start, end = configure_sidebar()
        >>> print(f"Analyzing {ticker} from {start} to {end}")
    """
    st.sidebar.title("📊 Analysis Parameters")

    st.sidebar.markdown("---")

    # Ticker input
    ticker = st.sidebar.text_input(
        label="Stock Ticker",
        value="AAPL",
        placeholder="e.g., AAPL, GOOGL, MSFT",
        help="Enter stock ticker symbol (uppercase)",
    ).strip().upper()

    st.sidebar.markdown("---")

    # Date range inputs
    st.sidebar.subheader("📅 Date Range")

    # Default dates: last 1 year
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=365)

    start = st.sidebar.date_input(
        label="Start Date",
        value=start_date,
        help="Beginning of analysis period",
    )

    end = st.sidebar.date_input(
        label="End Date",
        value=end_date,
        help="End of analysis period",
    )

    st.sidebar.markdown("---")

    # Convert dates to strings
    start_str = start.strftime("%Y-%m-%d")
    end_str = end.strftime("%Y-%m-%d")

    logger.info(
        f"Sidebar configured: ticker={ticker}, "
        f"dates={start_str} to {end_str}"
    )

    return ticker, start_str, end_str


def load_and_process_data(
    ticker: str,
    start: str,
    end: str,
) -> Optional[pd.DataFrame]:
    """
    Load stock data and calculate technical indicators.

    Fetches data from yfinance, calculates moving averages, daily returns,
    and volatility. Includes comprehensive error handling.

    Args:
        ticker: Stock ticker symbol.
        start: Start date in 'YYYY-MM-DD' format.
        end: End date in 'YYYY-MM-DD' format.

    Returns:
        DataFrame with stock data and indicators, or None if error occurs.

    Example:
        >>> df = load_and_process_data('AAPL', '2023-01-01', '2023-12-31')
        >>> if df is not None:
        ...     print(df.columns)
    """
    try:
        with st.spinner(f"Fetching data for {ticker}..."):
            # Fetch stock data
            df = get_stock_data(ticker, start, end)

            # Calculate indicators
            logger.info(f"Calculating indicators for {ticker}")
            df = add_moving_averages(df, [20, 50])
            df = calculate_daily_returns(df)
            df["Volatility"] = calculate_volatility(df, window=20)

            logger.info(f"Data loaded and processed for {ticker}: {len(df)} rows")
            return df

    except InvalidTickerError as e:
        st.error(f"❌ Invalid Ticker: {str(e)}")
        logger.error(f"Invalid ticker error: {e}")
        return None

    except DataFetchError as e:
        st.error(f"❌ Data Fetch Error: {str(e)}")
        logger.error(f"Data fetch error: {e}")
        return None

    except ValueError as e:
        st.error(f"❌ Invalid Input: {str(e)}")
        logger.error(f"Value error: {e}")
        return None

    except Exception as e:
        st.error(f"❌ Unexpected Error: {str(e)}")
        logger.error(f"Unexpected error: {e}")
        return None


def display_metrics(df: pd.DataFrame, ticker: str) -> None:
    """
    Display key financial metrics in the dashboard.

    Shows current price, 20-day volatility, and average daily return
    in professional metric cards.

    Args:
        df: Stock data dataframe with calculated indicators.
        ticker: Stock ticker symbol (for logging).

    Example:
        >>> display_metrics(df, 'AAPL')
    """
    st.subheader("📈 Key Metrics")

    # Calculate metrics
    current_price = df["Close"].iloc[-1]
    previous_price = df["Close"].iloc[-2] if len(df) > 1 else current_price
    price_change = current_price - previous_price
    price_change_pct = (price_change / previous_price) * 100

    volatility_20 = df["Volatility"].iloc[-1]
    avg_daily_return = df["Daily_Return"].mean()

    logger.info(
        f"Metrics calculated for {ticker}: "
        f"price=${current_price:.2f}, "
        f"vol={volatility_20:.4f}, "
        f"return={avg_daily_return:.6f}"
    )

    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Current Price",
            value=f"${current_price:.2f}",
            delta=f"${price_change:.2f} ({price_change_pct:+.2f}%)",
        )

    with col2:
        st.metric(
            label="20-Day Volatility",
            value=f"{volatility_20:.4f}",
            help="Standard deviation of daily returns",
        )

    with col3:
        st.metric(
            label="Avg Daily Return",
            value=f"{avg_daily_return*100:.4f}%",
            help="Average daily percentage change",
        )

    with col4:
        # Calculate price range
        period_high = df["Close"].max()
        period_low = df["Close"].min()
        st.metric(
            label="52-Week Range",
            value=f"${period_high:.2f}",
            delta=f"L: ${period_low:.2f}",
            help="High and low prices in selected period",
        )


def display_charts(df: pd.DataFrame, ticker: str) -> None:
    """
    Display interactive charts in the dashboard.

    Renders price chart with moving averages and volume chart
    using professional Plotly visualizations.

    Args:
        df: Stock data dataframe.
        ticker: Stock ticker symbol.

    Example:
        >>> display_charts(df, 'AAPL')
    """
    st.subheader("📊 Charts & Analysis")

    # Combined price and volume chart
    logger.info(f"Rendering combo chart for {ticker}")
    fig_combo = plot_price_volume_combo(df, ticker=ticker, height=800)
    st.plotly_chart(fig_combo, use_container_width=True)

    # Additional statistics
    st.subheader("📋 Data Summary")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Price Statistics**")
        price_stats = df["Close"].describe()
        st.dataframe(
            price_stats,
            use_container_width=True,
        )

    with col2:
        st.write("**Volume Statistics**")
        volume_stats = df["Volume"].describe()
        st.dataframe(
            volume_stats,
            use_container_width=True,
        )


def display_data_table(df: pd.DataFrame) -> None:
    """
    Display raw data table with recent entries.

    Shows the most recent 20 trading days with all calculated indicators.

    Args:
        df: Stock data dataframe.

    Example:
        >>> display_data_table(df)
    """
    st.subheader("📋 Recent Data (Last 20 Days)")

    # Select relevant columns for display
    display_cols = [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume",
        "MA20",
        "MA50",
        "Daily_Return",
        "Volatility",
    ]

    # Filter to available columns
    available_cols = [col for col in display_cols if col in df.columns]

    # Get last 20 rows
    recent_data = df[available_cols].tail(20).copy()

    # Format numeric columns
    for col in recent_data.columns:
        if col == "Volume":
            recent_data[col] = recent_data[col].apply(lambda x: f"{x:,.0f}")
        elif col in ["Open", "High", "Low", "Close", "MA20", "MA50"]:
            recent_data[col] = recent_data[col].apply(lambda x: f"${x:.2f}")
        elif col in ["Daily_Return"]:
            recent_data[col] = recent_data[col].apply(
                lambda x: f"{x*100:.4f}%" if pd.notna(x) else "N/A"
            )
        elif col in ["Volatility"]:
            recent_data[col] = recent_data[col].apply(
                lambda x: f"{x:.4f}" if pd.notna(x) else "N/A"
            )

    st.dataframe(
        recent_data,
        use_container_width=True,
        height=400,
    )


def main() -> None:
    """
    Main application entry point.

    Orchestrates the dashboard flow: configuration, data loading,
    metric display, and chart rendering.

    Example:
        >>> main()
    """
    # Header
    st.markdown(
        '<div class="header-title">📈 DashMark</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="subheader">Professional Stock Analysis Dashboard</div>',
        unsafe_allow_html=True,
    )

    logger.info("Dashboard started")

    # Configure sidebar and get parameters
    ticker, start, end = configure_sidebar()

    # Validate ticker
    if not ticker:
        st.warning("⚠️ Please enter a stock ticker symbol")
        return

    # Load and process data
    df = load_and_process_data(ticker, start, end)

    if df is None:
        st.stop()

    # Display metrics
    display_metrics(df, ticker)

    # Display charts
    display_charts(df, ticker)

    # Display data table
    display_data_table(df)

    # Footer
    st.markdown("---")
    st.markdown(
        """
        **DashMark** - Stock Analysis Dashboard v1.0
        
        Built with Python, Streamlit, and yfinance.
        Data from Yahoo Finance. Last updated: Daily.
        """
    )

    logger.info("Dashboard rendered successfully")


if __name__ == "__main__":
    main()
