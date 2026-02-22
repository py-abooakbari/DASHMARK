# DashMark – Stock Analysis Dashboard

A professional, production-ready Python stock analysis dashboard built with Streamlit. Analyze technical indicators, visualize price trends with moving averages, and track volatility for informed trading decisions.

![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Code Quality](https://img.shields.io/badge/code%20quality-production--grade-brightgreen.svg)

## Features

### 📊 Technical Analysis
- **Moving Averages**: Configurable simple moving averages (MA20, MA50, MA200)
- **Daily Returns**: Automatic calculation of daily percentage changes
- **Volatility**: 20-day rolling standard deviation for risk assessment
- **RSI Indicator**: Relative Strength Index for momentum analysis (bonus feature)

### 📈 Interactive Visualizations
- **Price Charts**: Professional candlestick and line charts with Plotly
- **Volume Analysis**: Color-coded volume bars (green for up days, red for down)
- **Combined View**: Synchronized price and volume analysis
- **Live Data**: Real-time data from Yahoo Finance

### 🎯 Dashboard Features
- **Real-time Metrics**: Current price, volatility, and average returns
- **Data Explorer**: Recent trading data with all calculated indicators
- **Responsive Design**: Works seamlessly on desktop and mobile
- **Error Handling**: Graceful error messages and input validation

## Tech Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Frontend** | Streamlit | 1.28.1+ |
| **Data Processing** | Pandas | 2.1.3+ |
| **Numerical Computing** | NumPy | 1.24.3+ |
| **Data Source** | yfinance | 0.2.32+ |
| **Visualization** | Plotly | 5.18.0+ |
| **Testing** | pytest | 7.4.3+ |
| **Language** | Python | 3.11+ |

## Project Structure

```
stock-analysis-dashboard/
│
├── app.py                    # Main Streamlit application
├── utils/
│   ├── fetch_data.py        # Yahoo Finance data fetching
│   ├── indicators.py        # Technical indicators (MA, returns, volatility)
│   └── charts.py            # Plotly chart generation
│
├── tests/
│   └── test_indicators.py   # Comprehensive pytest suite (40+ tests)
│
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── .gitignore               # Git exclusions
```

## Installation

### Prerequisites
- Python 3.11 or higher
- pip or conda

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/stock-analysis-dashboard.git
   cd stock-analysis-dashboard
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the dashboard**
   ```bash
   streamlit run app.py
   ```

5. **Access the dashboard**
   - Open your browser to `http://localhost:8501`
   - Start analyzing stocks immediately!

## Usage

### Basic Workflow

1. **Enter Ticker Symbol**
   - In the left sidebar, enter a stock ticker (e.g., AAPL, GOOGL, MSFT)
   - Tickers are case-insensitive

2. **Select Date Range**
   - Choose start and end dates using the date pickers
   - Default: Last 1 year of data

3. **View Analysis**
   - **Metrics Section**: Current price, volatility, returns, and price range
   - **Charts Section**: Interactive price and volume analysis
   - **Data Table**: Last 20 trading days with all indicators

### Example Analysis

```python
# Command line
streamlit run app.py

# Then in the dashboard:
# - Ticker: AAPL
# - Start: 2023-01-01
# - End: 2024-01-01
# Result: Full technical analysis with charts and metrics
```

## Code Quality & Standards

### PEP 8 Compliance
- ✅ 100% PEP 8 compliant code
- ✅ Maximum line length: 88 characters
- ✅ Proper import organization

### Type Hints
- ✅ Full type annotations on all functions
- ✅ Return type specifications
- ✅ Argument validation with meaningful errors

### Documentation
- ✅ Google-style docstrings on all modules and functions
- ✅ Comprehensive parameter descriptions
- ✅ Usage examples in docstrings
- ✅ Exception documentation

### Logging
- ✅ Configured logging at module level
- ✅ INFO, DEBUG, WARNING, ERROR levels
- ✅ Production-ready monitoring capability

### Testing
- ✅ 40+ comprehensive unit tests
- ✅ 4 integration tests
- ✅ Edge case coverage
- ✅ Mutation testing (immutability verification)
- ✅ Run with: `pytest tests/ -v --cov=utils`

## API Reference

### Data Fetching (`utils/fetch_data.py`)

```python
from utils.fetch_data import get_stock_data

# Fetch historical data
df = get_stock_data('AAPL', '2023-01-01', '2023-12-31')
# Returns: DataFrame with OHLCV data
```

**Exceptions:**
- `InvalidTickerError`: Ticker doesn't exist or returns no data
- `DataFetchError`: Network or API issues

### Technical Indicators (`utils/indicators.py`)

```python
from utils.indicators import (
    add_moving_averages,
    calculate_daily_returns,
    calculate_volatility,
)

# Add moving averages
df = add_moving_averages(df, [20, 50, 200])

# Calculate daily returns
df = calculate_daily_returns(df)

# Calculate volatility
volatility = calculate_volatility(df, window=20)
```

### Charting (`utils/charts.py`)

```python
from utils.charts import plot_price_with_ma, plot_volume

# Create interactive charts
fig_price = plot_price_with_ma(df)
fig_volume = plot_volume(df)

# Display in Streamlit
st.plotly_chart(fig_price)
```

## Performance

### Data Loading
- **1 year of data**: ~250 trading days, loaded in <2 seconds
- **5 years of data**: ~1,250 trading days, loaded in <5 seconds
- **Caching**: Streamlit caching enabled for faster reruns

### Chart Rendering
- **Plotly interactive charts**: Full responsiveness and zoom capability
- **Sub-second update**: Charts update instantly on parameter changes

## Error Handling

The dashboard includes comprehensive error handling:

```python
# Invalid ticker
❌ Invalid Ticker: No data found for ticker 'XYZ'. 
   Please verify the ticker symbol is correct.

# Network error
❌ Data Fetch Error: Failed to fetch data from Yahoo Finance

# Invalid date format
❌ Invalid Input: Date format must be 'YYYY-MM-DD'
```

## Configuration

### Environment Variables (Optional)
```bash
# Set custom logging level
export LOG_LEVEL=DEBUG

# Disable caching (Streamlit)
streamlit run app.py --logger.level=debug
```

### Streamlit Config
Edit `.streamlit/config.toml` to customize:
- Theme (light/dark)
- Page width and margins
- Font family
- Caching behavior

## Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run with Coverage Report
```bash
pytest tests/ -v --cov=utils --cov-report=html
```

### Run Specific Test Class
```bash
pytest tests/test_indicators.py::TestAddMovingAverages -v
```

### Test Coverage Breakdown
- `fetch_data.py`: Error handling, input validation
- `indicators.py`: Calculations, immutability, edge cases
- `charts.py`: Chart generation, error handling
- `app.py`: Integration tested via manual dashboard runs

## Deployment

### Streamlit Cloud (Recommended)

1. Push code to GitHub
2. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
3. Create new app
4. Select your repository and file
5. Dashboard deployed!

### Docker (Production)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

Build and run:
```bash
docker build -t DashMark .
docker run -p 8501:8501 DashMark
```

### Self-Hosted

1. Install Python 3.11+
2. Clone repository
3. Create virtual environment
4. Install requirements
5. Run: `streamlit run app.py`
6. Access via `http://your-server:8501`

## Data Source

All data is fetched from **Yahoo Finance** via the `yfinance` library:
- ✅ Free and open-source
- ✅ No API key required
- ✅ Daily OHLCV data
- ✅ Covers 10,000+ stocks and ETFs

**Note**: Data is typically updated daily after market close.

## Limitations

- Data from Yahoo Finance may have slight delays
- Volume data may vary between different sources
- International stocks (non-US) may have limited historical data
- Real-time minute-level data not supported (daily only)

## Future Enhancements

- [ ] Real-time WebSocket data updates
- [ ] User authentication and portfolio tracking
- [ ] Email alerts for price milestones
- [ ] Advanced indicators (Bollinger Bands, MACD, Stochastic)
- [ ] Machine learning price predictions
- [ ] Multi-stock comparison dashboard
- [ ] Export to CSV/PDF reports

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Standards
- Follow PEP 8 (validated with `black`)
- Add type hints to all new functions
- Add unit tests for new features
- Ensure all tests pass: `pytest tests/ -v`
- Update README.md with new features

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This dashboard is for educational and informational purposes only. It is not financial advice. Always conduct your own research and consult with a financial advisor before making investment decisions.

## Contact & Support

- **Issues**: Report bugs via GitHub Issues
- **Discussions**: Feature requests and discussions in GitHub Discussions
- **Email**: your-email@example.com

## Acknowledgments

- **yfinance**: Financial data from Yahoo Finance
- **Streamlit**: Amazing web framework for data apps
- **Plotly**: Interactive visualization library
- **Pandas**: Data manipulation and analysis

---

## Why I Built This

I built DashMark to deepen my understanding of financial data analysis,
technical indicators, and production-grade Python application design.

This project focuses not only on visualization, but also on:

- Clean architecture
- Modular design
- Unit testing
- Error handling
- Deployment readiness

My goal was to simulate how a real-world analytics tool would be built
in a professional environment.

**Made with ❤️ for traders and investors worldwide**

**Version**: 1.0.0 | **Last Updated**: 2026-02-16
