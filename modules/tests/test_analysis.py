import unittest
import numpy as np
import pandas as pd
import math

from modules.my_package.analysis import DescriptiveStats
from modules.my_package.data_checks import DataChecks
from modules.my_package.exceptions import FinancialAssetError


# Tests for DataChecks.check_dataframe
class TestCheckDataframe(unittest.TestCase):

    def setUp(self):
        # Correctly formatted DataFrames for testing
        dates = pd.date_range(start="2023-01-01", periods=5, freq="D")
        self.x_valid = pd.DataFrame({
            "Feature1": [1.0, 2.0, 3.0, 4.0, 5.0],
            "Feature2": [10, 20, 30, 40, 50]
        })
        self.y_valid = pd.DataFrame(
            {"Target": [0.1, 0.2, 0.3, 0.4, 0.5]}, index=dates
        )
        self.y_valid.index.name = "date"

    def test_valid_dataframes(self):
        """Test with valid x and y DataFrames."""
        DataChecks.check_dataframe(self.x_valid, self.y_valid)

    def test_y_wrong_columns(self):
        """Test that y raises an error if it does not have exactly one column."""
        y_invalid = self.y_valid.copy()
        y_invalid["Extra"] = [0.5, 0.4, 0.3, 0.2, 0.1]
        with self.assertRaises(AssertionError) as context:
            DataChecks.check_dataframe(self.x_valid, y_invalid)
        self.assertEqual(str(context.exception), "The 'y' DataFrame must have 1 column.")

    def test_y_wrong_index_name(self):
        """Test that y raises an error if its index name is not 'date'."""
        y_invalid = self.y_valid.copy()
        y_invalid.index.name = "not_date"
        with self.assertRaises(AssertionError) as context:
            DataChecks.check_dataframe(self.x_valid, y_invalid)
        self.assertEqual(str(context.exception), "The name of the index must be 'date'.")

    def test_y_index_not_datetime(self):
        """Test that y raises an error if its index is not datetime type."""
        y_invalid = self.y_valid.copy()
        y_invalid.index = [1, 2, 3, 4, 5]
        with self.assertRaises(AssertionError) as context:
            DataChecks.check_dataframe(self.x_valid, y_invalid)
        self.assertEqual(str(context.exception), "The index must be of datetime type.")

    def test_y_wrong_dtype(self):
        """Test that y raises an error if its column is not float type."""
        y_invalid = self.y_valid.copy()
        y_invalid["Target"] = [1, 2, 3, 4, 5]  # Integer type
        with self.assertRaises(AssertionError) as context:
            DataChecks.check_dataframe(self.x_valid, y_invalid)
        self.assertEqual(str(context.exception), "The first column must be of float type.")

    def test_x_wrong_columns(self):
        """Test that x raises an error if it does not have at least one column."""
        x_invalid = self.x_valid.iloc[:, :0]  # No columns
        with self.assertRaises(ValueError) as context:
            DataChecks.check_dataframe(x_invalid, self.y_valid)
        self.assertEqual(str(context.exception), "DataFrame 'x' must have at least one column.")

    def test_x_wrong_rows(self):
        """Test that x raises an error if it does not have at least two rows."""
        x_invalid = self.x_valid.iloc[:1, :]  # Only one row
        with self.assertRaises(ValueError) as context:
            DataChecks.check_dataframe(x_invalid, self.y_valid)
        self.assertEqual(str(context.exception), "DataFrame 'x' must have at least two rows.")

    def test_x_non_numeric_columns(self):
        """Test that x raises an error if it contains non-numeric columns."""
        x_invalid = self.x_valid.copy()
        x_invalid["NonNumeric"] = ["a", "b", "c", "d", "e"]
        with self.assertRaises(ValueError) as context:
            DataChecks.check_dataframe(x_invalid, self.y_valid)
        self.assertEqual(str(context.exception), "All columns in 'x' must be numeric.")

    def test_x_y_row_mismatch(self):
        """Test that an error is raised if x and y do not have the same number of rows."""
        x_invalid = self.x_valid.iloc[:-1, :]  # Remove last row
        with self.assertRaises(ValueError) as context:
            DataChecks.check_dataframe(x_invalid, self.y_valid)
        self.assertEqual(str(context.exception), "DataFrame 'x' and 'y' must have the same number of rows.")


# Tests for DescriptiveStats.calculate_return
class TestCalculateReturn(unittest.TestCase):

    def test_simple_return_two_values(self):
        """Test simple return calculation with two numeric values."""
        result = DescriptiveStats.calculate_return(100, 110, method='simple')
        self.assertAlmostEqual(result, 0.1)

    def test_log_return_two_values(self):
        """Test log return calculation with two numeric values."""
        result = DescriptiveStats.calculate_return(100, 110, method='log')
        self.assertAlmostEqual(result, math.log(110 / 100))

    def test_invalid_prices_two_values(self):
        """Test that invalid (zero or negative) prices raise an error."""
        with self.assertRaises(FinancialAssetError.InvalidPriceError):
            DescriptiveStats.calculate_return(100, -110, method='simple')

    def test_invalid_method_two_values(self):
        """Test that an invalid method raises an error."""
        with self.assertRaises(FinancialAssetError.InvalidMethodError):
            DescriptiveStats.calculate_return(100, 110, method='invalid')

    def test_simple_return_dataframe(self):
        """Test simple return calculation with a DataFrame."""
        df = pd.DataFrame({"price": [100, 110, 120]})
        result = DescriptiveStats.calculate_return(df, method='simple')
        expected = pd.DataFrame({"price": [None, 0.1, 0.090909]})
        pd.testing.assert_frame_equal(result, expected, check_dtype=False)

    def test_log_return_dataframe(self):
        """Test log return calculation with a DataFrame."""
        df = pd.DataFrame({"price": [100, 110, 120]})
        result = DescriptiveStats.calculate_return(df, method='log')
        expected = pd.DataFrame({"price": [None, math.log(110 / 100), math.log(120 / 110)]})
        pd.testing.assert_frame_equal(result, expected, check_dtype=False)

    def test_dataframe_missing_price_column(self):
        """Test that missing 'price' column in DataFrame raises an error."""
        df = pd.DataFrame({"other_column": [100, 110, 120]})
        with self.assertRaises(FinancialAssetError.MissingPriceColumnError):
            DescriptiveStats.calculate_return(df, method='simple')

    def test_dataframe_invalid_prices(self):
        """Test that non-positive prices in DataFrame raise an error."""
        df = pd.DataFrame({"price": [100, 0, 120]})
        with self.assertRaises(FinancialAssetError.InvalidPriceError):
            DescriptiveStats.calculate_return(df, method='simple')

    def test_invalid_method_dataframe(self):
        """Test that an invalid method raises an error for DataFrame input."""
        df = pd.DataFrame({"price": [100, 110, 120]})
        with self.assertRaises(FinancialAssetError.InvalidMethodError):
            DescriptiveStats.calculate_return(df, method='invalid')

    def test_dataframe_too_few_prices(self):
        """Test that a DataFrame with fewer than two prices raises an error."""
        df = pd.DataFrame({"price": [100]})
        with self.assertRaises(ValueError):
            DescriptiveStats.calculate_return(df, method='simple')


# Tests for DescriptiveStats.calculate_cumulative_perf
class TestCalculateCumulativePerf(unittest.TestCase):

    def test_calculate_cumulative_perf_prices(self):
        # Test avec des prix
        data = {'price': [100, 102, 101, 104, 107]}
        df = pd.DataFrame(data)

        # Appel de la méthode
        result = DescriptiveStats.calculate_cumulative_performance(df, prices_or_rets='prices')

        # Vérification du résultat (nous avons les rendements cumulés)
        expected_result = pd.Series([np.nan, 0.02, 0.0297, 0.059, 0.0707], name='price')
        np.testing.assert_allclose(result.squeeze(), expected_result, rtol=1e-1, atol=1e-1)

    def test_calculate_cumulative_perf_rets(self):
        # Test avec des rendements
        data = {'rets': [0.02, 0.01, -0.01, 0.03, 0.02]}
        df = pd.DataFrame(data)

        # Appel de la méthode
        result = DescriptiveStats.calculate_cumulative_performance(df, prices_or_rets='rets')

        # Vérification du résultat des rendements cumulés
        expected_result = pd.Series([0.02, 0.03, 0.02, 0.05, 0.07], name='rets')
        np.testing.assert_allclose(result.squeeze(), expected_result, rtol=1e-1, atol=1e-1)

    def test_invalid_input_type(self):
        # Test avec un type d'entrée incorrect
        with self.assertRaises(FinancialAssetError.IncorrectInputType):
            DescriptiveStats.calculate_cumulative_performance("not_a_dataframe", prices_or_rets='rets')

    def test_invalid_price_values(self):
        # Test avec des valeurs de prix invalides
        data = {'price': [100, 102, 0, 104, 107]}  # Prix égal à 0
        df = pd.DataFrame(data)

        with self.assertRaises(ValueError):
            DescriptiveStats.calculate_cumulative_performance(df, prices_or_rets='prices')


class TestCalculateAnnualizedPerf(unittest.TestCase):

    def test_calculate_cumulative_perf_prices(self):
        # Test avec des prix
        data = {'price': [100, 102, 101, 104, 107]}
        df = pd.DataFrame(data)

        # Appel de la méthode
        result = DescriptiveStats.calculate_cumulative_performance(df, prices_or_rets='prices')

        # Vérification du résultat (nous avons les rendements cumulés)
        expected_result = pd.Series([np.nan, 0.02, 0.0297, 0.059, 0.0707], name='price')
        np.testing.assert_allclose(result.squeeze(), expected_result, rtol=1e-1, atol=1e-1)

    def test_calculate_cumulative_perf_rets(self):
        # Test avec des rendements
        data = {'rets': [0.02, 0.01, -0.01, 0.03, 0.02]}
        df = pd.DataFrame(data)

        # Appel de la méthode
        result = DescriptiveStats.calculate_cumulative_performance(df, prices_or_rets='rets')

        # Vérification du résultat des rendements cumulés
        expected_result = pd.Series([0.02, 0.03, 0.02, 0.05, 0.07], name='rets')
        np.testing.assert_allclose(result.squeeze(), expected_result, rtol=1e-1, atol=1e-1)

    def test_invalid_input_type(self):
        # Test with an incorrect input type
        with self.assertRaises(FinancialAssetError.IncorrectInputType) as cm:
            DescriptiveStats.calculate_cumulative_performance("not_a_dataframe", prices_or_rets='rets')

        # Vérifiez le message d'erreur exact
        self.assertTrue(
            "Argument 'df' must be of type <class 'pandas.core.frame.DataFrame'>" in str(cm.exception),
            f"Expected error message, but got: {cm.exception}"
        )

    def test_invalid_price_values(self):
        # Test avec des valeurs de prix invalides
        data = {'price': [100, 102, 0, 104, 107]}  # Prix égal à 0
        df = pd.DataFrame(data)

        with self.assertRaises(ValueError):
            DescriptiveStats.calculate_cumulative_performance(df, prices_or_rets='prices')


class TestCalculateVolatility(unittest.TestCase):

    def test_calculate_volatility_daily(self):
        # Test volatility for daily returns
        data = {'rets': [0.02, -0.01, 0.01, 0.03, -0.02]}
        df = pd.DataFrame(data)

        # Call the method to calculate volatility
        result = DescriptiveStats.calculate_volatility(df, freq='d', pct=False, downside=False)

        # Calculate expected result manually
        expected_result = np.std([0.02, -0.01, 0.01, 0.03, -0.02]) * np.sqrt(252)

        self.assertAlmostEqual(result.iloc[0, 0], expected_result, places=4)

    def test_calculate_volatility_weekly(self):
        # Test volatility for weekly returns
        data = {'rets': [0.05, -0.02, 0.03, 0.04, -0.01]}
        df = pd.DataFrame(data)

        # Call the method to calculate volatility
        result = DescriptiveStats.calculate_volatility(df, freq='w', pct=False, downside=False)

        # Calculate expected result manually
        expected_result = np.std([0.05, -0.02, 0.03, 0.04, -0.01]) * np.sqrt(52)

        self.assertAlmostEqual(result.iloc[0, 0], expected_result, places=4)

    def test_calculate_volatility_monthly(self):
        # Test volatility for monthly returns
        data = {'rets': [0.10, -0.05, 0.06, 0.08, -0.02]}
        df = pd.DataFrame(data)

        # Call the method to calculate volatility
        result = DescriptiveStats.calculate_volatility(df, freq='m', pct=False, downside=False)

        # Calculate expected result manually
        expected_result = np.std([0.10, -0.05, 0.06, 0.08, -0.02]) * np.sqrt(12)

        self.assertAlmostEqual(result.iloc[0, 0], expected_result, places=4)

    def test_calculate_volatility_percentage(self):
        # Test volatility as a percentage
        data = {'rets': [0.02, -0.01, 0.01, 0.03, -0.02]}
        df = pd.DataFrame(data)

        # Call the method to calculate volatility as percentage
        result = DescriptiveStats.calculate_volatility(df, freq='d', pct=True, downside=False)

        # Calculate expected result manually
        expected_result = np.std([0.02, -0.01, 0.01, 0.03, -0.02]) * np.sqrt(252) * 100

        self.assertAlmostEqual(result.iloc[0, 0], expected_result, places=4)

    def test_calculate_downside_volatility(self):
        # Test volatility for downside (negative returns only)
        data = {'rets': [0.02, -0.01, 0.01, 0.03, -0.02]}
        df = pd.DataFrame(data)

        # Call the method to calculate downside volatility
        result = DescriptiveStats.calculate_volatility(df, freq='d', pct=False, downside=True)

        # Calculate expected result manually
        downside_returns = [x for x in [0.02, -0.01, 0.01, 0.03, -0.02] if x < 0]
        expected_result = np.std(downside_returns) * np.sqrt(252)

        self.assertAlmostEqual(result.iloc[0, 0], expected_result, places=4)


class TestCalculateSharpeRatio(unittest.TestCase):

    def test_calculate_sharpe_ratio_daily(self):
        data_ret = {'asset1': [0.02, -0.01, 0.01, 0.03, -0.02]}
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_rf.index.name = 'date'

        result = DescriptiveStats.calculate_sharpe_ratio(df_ret, df_rf, freq='d', spec='sharpe')
        expected_result = (df_ret.mean().values - df_rf.mean().values) / np.std(df_ret.values, axis=0) * np.sqrt(252)
        self.assertAlmostEqual(result.iloc[0, 0], expected_result[0], places=4)

    def test_calculate_sortino_ratio_daily(self):
        # Test Sortino ratio for daily returns
        data_ret = {'asset1': [0.02, -0.01, 0.01, 0.03, -0.02]}
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_rf.index.name = 'date'

        # Call the method to calculate Sortino ratio
        result = DescriptiveStats.calculate_sharpe_ratio(df_ret, df_rf, freq='d', spec='sortino')

        # Manually compute expected result (Sortino ratio)
        downside_vol = np.std(df_ret[df_ret < 0], axis=0)
        expected_result = (df_ret.mean().values - df_rf.mean().values) / downside_vol * np.sqrt(252)

        # Assert if the result is almost equal
        self.assertAlmostEqual(result.iloc[0, 0], expected_result.iloc[0], places=4)

    def test_calculate_sharpe_ratio_weekly(self):
        # Test Sharpe ratio for weekly returns
        data_ret = {'asset1': [0.05, -0.02, 0.03, 0.04, -0.01]}
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_rf.index.name = 'date'

        # Call the method to calculate Sharpe ratio
        result = DescriptiveStats.calculate_sharpe_ratio(df_ret, df_rf, freq='w', spec='sharpe')

        # Manually compute expected result (Sharpe ratio)
        expected_result = (df_ret.mean().values - df_rf.mean().values) / np.std(df_ret, axis=0) * np.sqrt(52)

        # Assert if the result is almost equal
        self.assertAlmostEqual(result.iloc[0, 0], expected_result.iloc[0], places=4)

    def test_calculate_sortino_ratio_weekly(self):
        # Test Sortino ratio for weekly returns
        data_ret = {'asset1': [0.05, -0.02, 0.03, 0.04, -0.01]}
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_rf.index.name = 'date'

        # Call the method to calculate Sortino ratio
        result = DescriptiveStats.calculate_sharpe_ratio(df_ret, df_rf, freq='w', spec='sortino')

        # Manually compute expected result (Sortino ratio)
        downside_vol = np.std(df_ret[df_ret < 0], axis=0)
        expected_result = (df_ret.mean().values - df_rf.mean().values) / downside_vol * np.sqrt(52)

        # Assert if the result is almost equal
        self.assertAlmostEqual(result.iloc[0, 0], expected_result.iloc[0], places=4)

    def test_invalid_input_type_df_ret(self):
        # Test with invalid input type for df_ret
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001]}
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_rf.index.name = 'date'

        with self.assertRaises(FinancialAssetError.IncorrectInputType):
            DescriptiveStats.calculate_sharpe_ratio("not_a_dataframe", df_rf, freq='d', spec='sharpe')

    def test_invalid_input_type_df_rf(self):
        # Test with invalid input type for df_rf
        data_ret = {'asset1': [0.02, -0.01, 0.01, 0.03, -0.02]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'

        with self.assertRaises(FinancialAssetError.IncorrectInputType):
            DescriptiveStats.calculate_sharpe_ratio(df_ret, "not_a_dataframe", freq='d', spec='sharpe')

    def test_invalid_input_type_freq(self):
        # Test with invalid input type for freq
        data_ret = {'asset1': [0.02, -0.01, 0.01, 0.03, -0.02]}
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_rf.index.name = 'date'

        with self.assertRaises(FinancialAssetError.IncorrectInputType):
            DescriptiveStats.calculate_sharpe_ratio(df_ret, df_rf, freq='invalid', spec='sharpe')

    def test_invalid_input_spec(self):
        # Test with invalid spec
        data_ret = {'asset1': [0.02, -0.01, 0.01, 0.03, -0.02]}
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_rf.index.name = 'date'

        with self.assertRaises(FinancialAssetError.IncorrectInputType):
            DescriptiveStats.calculate_sharpe_ratio(df_ret, df_rf, freq='d', spec='invalid')

    def test_mismatched_dataframes(self):
        data_ret = {'asset1': [0.02, -0.01, 0.01, 0.03, -0.02]}
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001, 0.02]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=6, freq='D'))
        df_rf.index.name = 'date'

        with self.assertRaises(ValueError):
            DescriptiveStats.calculate_sharpe_ratio(df_ret, df_rf, freq='d', spec='sharpe')

    def test_zero_std_in_returns(self):
        # Test with zero standard deviation in returns
        data_ret = {'asset1': [0.02, 0.02, 0.02, 0.02, 0.02]}
        data_rf = {'rf': [0.001, 0.001, 0.001, 0.001, 0.001]}
        df_ret = pd.DataFrame(data_ret, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_ret.index.name = 'date'
        df_rf = pd.DataFrame(data_rf, index=pd.date_range("2020-01-01", periods=5, freq='D'))
        df_rf.index.name = 'date'

        with self.assertRaises(ZeroDivisionError):
            DescriptiveStats.calculate_sharpe_ratio(df_ret, df_rf, freq='d', spec='sharpe')