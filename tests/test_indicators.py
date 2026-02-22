"""
Unit tests for the indicators module.

Tests for technical indicator calculations including moving averages,
daily returns, and volatility using pytest.
"""

import numpy as np
import pandas as pd
import pytest

from utils.indicators import (
    add_moving_averages,
    calculate_daily_returns,
    calculate_volatility,
)


class TestAddMovingAverages:
    """Test suite for add_moving_averages function."""

    @pytest.fixture
    def sample_data(self) -> pd.DataFrame:
        """Create sample stock data for testing."""
        return pd.DataFrame({
            "Close": [100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
            "Volume": [1000000, 1100000, 1200000, 1050000, 1300000,
                       1150000, 1250000, 1100000, 1400000, 1200000],
        })

    def test_add_ma_single_window(self, sample_data: pd.DataFrame) -> None:
        """Test moving average with single window size."""
        result = add_moving_averages(sample_data, [3])

        assert "MA3" in result.columns
        assert len(result) == len(sample_data)
        # First value should be the close price itself (min_periods=1)
        assert np.isclose(result["MA3"].iloc[0], 100)
        # Second value should be average of first 2 closes
        expected_ma3_2 = (100 + 101) / 2
        assert np.isclose(result["MA3"].iloc[1], expected_ma3_2)
        # Third value should be average of first 3 closes
        expected_ma3 = (100 + 101 + 102) / 3
        assert np.isclose(result["MA3"].iloc[2], expected_ma3)

    def test_add_ma_multiple_windows(self, sample_data: pd.DataFrame) -> None:
        """Test moving averages with multiple window sizes."""
        result = add_moving_averages(sample_data, [2, 5])

        assert "MA2" in result.columns
        assert "MA5" in result.columns
        assert len(result) == len(sample_data)
        # Original data should not be mutated
        assert "MA2" not in sample_data.columns

    def test_add_ma_preserves_original(self, sample_data: pd.DataFrame) -> None:
        """Test that add_moving_averages doesn't mutate original dataframe."""
        original_len = len(sample_data)
        original_cols = set(sample_data.columns)

        result = add_moving_averages(sample_data, [3])

        # Original should be unchanged
        assert len(sample_data) == original_len
        assert set(sample_data.columns) == original_cols
        # Result should have new columns
        assert "MA3" in result.columns

    def test_add_ma_missing_close_column(self) -> None:
        """Test error handling when Close column is missing."""
        df = pd.DataFrame({"Price": [100, 101, 102]})

        with pytest.raises(ValueError, match="Close"):
            add_moving_averages(df, [3])

    def test_add_ma_invalid_windows_type(self, sample_data: pd.DataFrame) -> None:
        """Test error handling when windows is not a list."""
        with pytest.raises(TypeError, match="list"):
            add_moving_averages(sample_data, 3)

    def test_add_ma_invalid_window_values(self, sample_data: pd.DataFrame) -> None:
        """Test error handling for invalid window values."""
        with pytest.raises(ValueError, match="positive"):
            add_moving_averages(sample_data, [0])

        with pytest.raises(TypeError, match="integers"):
            add_moving_averages(sample_data, [3.5])

    def test_add_ma_large_window(self, sample_data: pd.DataFrame) -> None:
        """Test moving average with window larger than dataset."""
        result = add_moving_averages(sample_data, [20])

        assert "MA20" in result.columns
        # With min_periods=1, all values should be valid (not NaN)
        assert result["MA20"].notna().all()

    def test_add_ma_window_of_one(self, sample_data: pd.DataFrame) -> None:
        """Test moving average with window of 1 (should equal close prices)."""
        result = add_moving_averages(sample_data, [1])

        assert "MA1" in result.columns
        # MA1 should equal Close prices (convert to same dtype for comparison)
        expected = result["Close"].astype('float64')
        actual = result["MA1"]
        pd.testing.assert_series_equal(
            actual,
            expected,
            check_names=False,
        )

    def test_add_ma_empty_dataframe(self) -> None:
        """Test handling of empty dataframe."""
        df = pd.DataFrame({"Close": []})

        # Empty dataframe should return an empty result, not raise
        result = add_moving_averages(df, [3])
        assert len(result) == 0
        assert "MA3" in result.columns


class TestCalculateDailyReturns:
    """Test suite for calculate_daily_returns function."""

    @pytest.fixture
    def sample_data(self) -> pd.DataFrame:
        """Create sample stock data for testing."""
        return pd.DataFrame({
            "Close": [100, 101, 99, 102, 105],
            "Volume": [1000000, 1100000, 1050000, 1200000, 1300000],
        })

    def test_daily_returns_calculation(self, sample_data: pd.DataFrame) -> None:
        """Test correct calculation of daily returns."""
        result = calculate_daily_returns(sample_data)

        assert "Daily_Return" in result.columns
        assert len(result) == len(sample_data)

        # First return should be NaN
        assert pd.isna(result["Daily_Return"].iloc[0])

        # Second return: (101 - 100) / 100 = 0.01
        expected_return_2 = (101 - 100) / 100
        assert np.isclose(result["Daily_Return"].iloc[1], expected_return_2)

        # Third return: (99 - 101) / 101 ≈ -0.0198
        expected_return_3 = (99 - 101) / 101
        assert np.isclose(result["Daily_Return"].iloc[2], expected_return_3)

    def test_daily_returns_preserves_original(
        self, sample_data: pd.DataFrame
    ) -> None:
        """Test that calculate_daily_returns doesn't mutate original."""
        original_cols = set(sample_data.columns)

        result = calculate_daily_returns(sample_data)

        # Original should be unchanged
        assert set(sample_data.columns) == original_cols
        # Result should have new column
        assert "Daily_Return" in result.columns

    def test_daily_returns_missing_close(self) -> None:
        """Test error handling when Close column is missing."""
        df = pd.DataFrame({"Price": [100, 101, 102]})

        with pytest.raises(ValueError, match="Close"):
            calculate_daily_returns(df)

    def test_daily_returns_single_row(self) -> None:
        """Test daily returns with single data point."""
        df = pd.DataFrame({"Close": [100]})
        result = calculate_daily_returns(df)

        assert "Daily_Return" in result.columns
        # Single value should be NaN
        assert pd.isna(result["Daily_Return"].iloc[0])

    def test_daily_returns_constant_prices(self) -> None:
        """Test daily returns when prices don't change."""
        df = pd.DataFrame({"Close": [100, 100, 100, 100]})
        result = calculate_daily_returns(df)

        # All non-first returns should be 0
        assert np.allclose(
            result["Daily_Return"].iloc[1:],
            0,
            equal_nan=True,
        )

    def test_daily_returns_negative_prices(self) -> None:
        """Test calculation handles negative price changes."""
        df = pd.DataFrame({"Close": [100, 90, 95, 85]})
        result = calculate_daily_returns(df)

        # Verify negative returns are calculated correctly
        assert result["Daily_Return"].iloc[1] < 0  # 90 < 100
        assert result["Daily_Return"].iloc[2] > 0  # 95 > 90
        assert result["Daily_Return"].iloc[3] < 0  # 85 < 95


class TestCalculateVolatility:
    """Test suite for calculate_volatility function."""

    @pytest.fixture
    def sample_data(self) -> pd.DataFrame:
        """Create sample stock data for testing."""
        # Create data with known returns
        prices = [100, 101, 102, 103, 104, 105, 106, 107, 108, 109]
        return pd.DataFrame({"Close": prices})

    def test_volatility_calculation(self, sample_data: pd.DataFrame) -> None:
        """Test volatility is calculated correctly."""
        result = calculate_volatility(sample_data, window=3)

        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)
        # First 2 values should be NaN (window - 1)
        assert pd.isna(result.iloc[0])
        assert pd.isna(result.iloc[1])
        # Should have numeric values after initial window
        assert not pd.isna(result.iloc[2])

    def test_volatility_window_parameter(self, sample_data: pd.DataFrame) -> None:
        """Test volatility with different window sizes."""
        vol_3 = calculate_volatility(sample_data, window=3)
        vol_5 = calculate_volatility(sample_data, window=5)

        # Both should be valid Series
        assert isinstance(vol_3, pd.Series)
        assert isinstance(vol_5, pd.Series)
        # Different windows may have different values
        assert len(vol_3) == len(vol_5)

    def test_volatility_invalid_window_type(self, sample_data: pd.DataFrame) -> None:
        """Test error handling for invalid window type."""
        with pytest.raises(TypeError, match="integer"):
            calculate_volatility(sample_data, window=3.5)

    def test_volatility_invalid_window_value(self, sample_data: pd.DataFrame) -> None:
        """Test error handling for invalid window value."""
        with pytest.raises(ValueError, match="positive"):
            calculate_volatility(sample_data, window=0)

    def test_volatility_missing_close(self) -> None:
        """Test error handling when Close column is missing."""
        df = pd.DataFrame({"Price": [100, 101, 102]})

        with pytest.raises(ValueError, match="Close"):
            calculate_volatility(df, window=2)

    def test_volatility_constant_prices(self) -> None:
        """Test volatility when prices are constant (no variation)."""
        df = pd.DataFrame({"Close": [100, 100, 100, 100, 100]})
        result = calculate_volatility(df, window=2)

        # Volatility of constant prices should be ~0
        valid_vol = result.dropna()
        assert np.allclose(valid_vol, 0, atol=1e-10)

    def test_volatility_high_variation(self) -> None:
        """Test volatility with high price variation."""
        df = pd.DataFrame({"Close": [100, 90, 110, 80, 120]})
        result = calculate_volatility(df, window=2)

        # Volatility should increase with variation
        valid_vol = result.dropna()
        assert valid_vol.mean() > 0

    def test_volatility_window_larger_than_data(
        self, sample_data: pd.DataFrame
    ) -> None:
        """Test volatility when window is larger than dataset."""
        result = calculate_volatility(sample_data, window=100)

        # Should handle gracefully
        assert isinstance(result, pd.Series)
        assert len(result) == len(sample_data)

    def test_volatility_series_name(self, sample_data: pd.DataFrame) -> None:
        """Test that volatility series has proper name."""
        result = calculate_volatility(sample_data, window=5)

        assert result.name == "Volatility_5"

    def test_volatility_default_window(self, sample_data: pd.DataFrame) -> None:
        """Test volatility with default window parameter."""
        result = calculate_volatility(sample_data)

        # Default window should be 20
        assert result.name == "Volatility_20"


class TestIntegration:
    """Integration tests for indicator functions."""

    @pytest.fixture
    def realistic_data(self) -> pd.DataFrame:
        """Create realistic stock data spanning multiple months."""
        np.random.seed(42)
        dates = pd.date_range("2023-01-01", periods=100, freq="D")
        closes = 100 + np.cumsum(np.random.randn(100) * 2)
        volumes = np.random.randint(900000, 1500000, 100)

        return pd.DataFrame({
            "Close": closes,
            "Volume": volumes,
        }, index=dates)

    def test_all_indicators_together(
        self, realistic_data: pd.DataFrame
    ) -> None:
        """Test calculating all indicators on realistic data."""
        # Add moving averages
        df = add_moving_averages(realistic_data, [20, 50])

        # Calculate daily returns
        df = calculate_daily_returns(df)

        # Calculate volatility
        df["Volatility"] = calculate_volatility(df, window=20)

        # Verify all columns exist
        assert "MA20" in df.columns
        assert "MA50" in df.columns
        assert "Daily_Return" in df.columns
        assert "Volatility" in df.columns

        # Verify data integrity
        assert len(df) == len(realistic_data)
        assert not df["Close"].isna().any()  # Original data intact

    def test_indicators_on_small_dataset(self) -> None:
        """Test indicators on small dataset (edge case)."""
        df = pd.DataFrame({"Close": [100, 101, 102]})

        result = add_moving_averages(df, [2])
        result = calculate_daily_returns(result)
        result["Volatility"] = calculate_volatility(result, window=2)

        # Should handle small datasets gracefully
        assert len(result) == 3
        assert "MA2" in result.columns
        assert "Daily_Return" in result.columns
        assert "Volatility" in result.columns

    def test_indicators_preserve_index(self) -> None:
        """Test that indicators preserve dataframe index."""
        dates = pd.date_range("2023-01-01", periods=5, freq="D")
        df = pd.DataFrame({"Close": [100, 101, 102, 103, 104]}, index=dates)

        result = add_moving_averages(df, [2])

        # Index should be preserved
        pd.testing.assert_index_equal(result.index, df.index)

    def test_no_mutation_chain(self) -> None:
        """Test that chaining operations doesn't mutate originals."""
        original = pd.DataFrame({"Close": [100, 101, 102, 103, 104]})
        original_cols = set(original.columns)

        # Chain operations
        result1 = add_moving_averages(original, [2])
        result2 = calculate_daily_returns(result1)
        result3 = result2.copy()
        result3["Volatility"] = calculate_volatility(result2, window=2)

        # Original should remain unchanged
        assert set(original.columns) == original_cols
        assert len(original.columns) == 1
