"""
DashMark utilities package.

Contains modules for data fetching, technical indicators, and charting.
"""

from utils.charts import (
    plot_price_volume_combo,
    plot_price_with_ma,
    plot_volume,
)
from utils.fetch_data import (
    DataFetchError,
    InvalidTickerError,
    get_stock_data,
    validate_ticker,
)
from utils.indicators import (
    add_moving_averages,
    add_rsi,
    calculate_daily_returns,
    calculate_volatility,
)

__all__ = [
    # Fetch data functions
    "get_stock_data",
    "validate_ticker",
    # Indicator functions
    "add_moving_averages",
    "calculate_daily_returns",
    "calculate_volatility",
    "add_rsi",
    # Chart functions
    "plot_price_with_ma",
    "plot_volume",
    "plot_price_volume_combo",
    # Exceptions
    "InvalidTickerError",
    "DataFetchError",
]
