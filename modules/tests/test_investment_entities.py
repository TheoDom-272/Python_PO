import unittest
import pandas as pd
import numpy as np
from modules.my_package.exceptions import FundError, IncorrectInputType
from modules.my_package.investment_entities import Fund, CompositeFund, LazyDescriptor

class TestFund(unittest.TestCase):
    def setUp(self):
        """Set up synthetic data for tests."""
        self.dates = pd.date_range(start="2020-01-01", periods=100, freq="D")
        self.returns = pd.DataFrame({
            "FundA": np.random.normal(0.001, 0.02, size=100),
        }, index=self.dates)

    def test_fund_initialization(self):
        """Test the initialization of the Fund class."""
        fund = Fund(name="FundA", returns=self.returns, freq="d")
        self.assertEqual(fund._name, "FundA")
        self.assertEqual(fund._freq, "d")
        pd.testing.assert_frame_equal(fund._returns, self.returns)

    def test_fund_repr(self):
        """Test the __repr__ method of the Fund class."""
        fund = Fund(name="FundA", returns=self.returns, freq="d")
        repr_str = fund.__repr__()
        self.assertIn("FundA", repr_str)
        self.assertIn("periods=100", repr_str)

    def test_invalid_returns_dataframe(self):
        """Test exception raised for invalid returns DataFrame."""
        with self.assertRaises(ValueError):
            Fund(name="InvalidFund", returns=pd.DataFrame(), freq="d")

    def test_invalid_metric_computation(self):
        """Test exception raised for invalid metric computation."""
        fund = Fund(name="FundA", returns=self.returns, freq="d")
        with self.assertRaises(FundError.MetricComputation):
            fund.sharpe_ratio()


class TestCompositeFund(unittest.TestCase):
    def setUp(self):
        """Set up synthetic data for tests."""
        self.dates = pd.date_range(start="2020-01-01", periods=100, freq="D",name='date')
        self.funds_data = pd.DataFrame({
            "FundA": np.random.normal(0.001, 0.02, size=100),
            "FundB": np.random.normal(0.0015, 0.025, size=100),
        }, index=self.dates)
        self.benchmark = pd.DataFrame({
            "Benchmark": np.random.normal(0.001, 0.02, size=100),
        }, index=self.dates)
        self.factors = pd.DataFrame({
            "Factor1": np.random.normal(0.001, 0.02, size=100),
            "Factor2": np.random.normal(0.001, 0.025, size=100),
        }, index=self.dates)
        self.riskfree = pd.DataFrame({
            "RiskFree": np.random.normal(0.001, 0.018, size=100),
        }, index=self.dates)

    def test_composite_fund_initialization(self):
        """Test the initialization of the CompositeFund class."""
        fund_a = Fund(name="FundA", returns=self.funds_data[["FundA"]], freq="d")
        fund_b = Fund(name="FundB", returns=self.funds_data[["FundB"]], freq="d")
        composite_fund = CompositeFund(
            funds=[fund_a, fund_b],
            benchmark=self.benchmark,
            factors=self.factors,
            riskfree=self.riskfree,
            freq="d"
        )
        self.assertEqual(len(composite_fund), 2)
        self.assertEqual(composite_fund._freq, "d")

    def test_add_fund(self):
        """Test adding a fund to the CompositeFund."""
        fund_a = Fund(name="FundA", returns=self.funds_data[["FundA"]], freq="d")
        composite_fund = CompositeFund(funds=[fund_a], freq="d")
        fund_b = Fund(name="FundB", returns=self.funds_data[["FundB"]], freq="d")
        composite_fund += fund_b
        self.assertEqual(len(composite_fund), 2)

    def test_remove_fund(self):
        """Test removing a fund from the CompositeFund."""
        fund_a = Fund(name="FundA", returns=self.funds_data[["FundA"]], freq="d")
        fund_b = Fund(name="FundB", returns=self.funds_data[["FundB"]], freq="d")
        composite_fund = CompositeFund(funds=[fund_a, fund_b], freq="d")
        composite_fund -= fund_b
        self.assertEqual(len(composite_fund), 1)

    def test_display_metrics(self):
        """Test the display_metrics method."""
        fund_a = Fund(name="FundA", returns=self.funds_data[["FundA"]], freq="d")
        composite_fund = CompositeFund(funds=[fund_a], benchmark=self.benchmark, factors=self.factors,
                                       riskfree=self.riskfree, freq="d")
        metrics = ["volatility", "excess_return"]

        result_data, time_series_data = composite_fund.display_metrics(metrics)

        self.assertIsInstance(result_data, pd.DataFrame)
        self.assertIsInstance(time_series_data, dict)
        self.assertTrue(all(isinstance(df, pd.DataFrame) for df in time_series_data.values()))

    def test_display_metrics_with_invalid_benchmark(self):
        """Test the display_metrics method with an invalid benchmark index."""

        invalid_benchmark = self.benchmark.copy()
        invalid_benchmark.index.name = None

        # Créer le fond avec un benchmark invalide
        fund_a = Fund(name="FundA", returns=self.funds_data[["FundA"]], freq="d")
        composite_fund = CompositeFund(
            funds=[fund_a],
            benchmark=invalid_benchmark,
            factors=self.factors,
            riskfree=self.riskfree,
            freq="d"
        )

        metrics = ["sharpe_ratio", "excess_return"]

        with self.assertRaises(FundError.MetricComputation):
            composite_fund.display_metrics(metrics)

    def test_invalid_fund_type(self):
        """Test exception raised for invalid fund type."""
        with self.assertRaises(IncorrectInputType):
            CompositeFund(funds="NotAList", freq="d")


class TestLazyDescriptor(unittest.TestCase):
    def test_lazy_descriptor_initialization(self):
        """Test LazyDescriptor initialization."""
        def mock_method(returns):
            return returns.mean()

        descriptor = LazyDescriptor(method=mock_method)
        self.assertEqual(descriptor.method, mock_method)
        self.assertIsNone(descriptor.name)

    def test_lazy_descriptor_get(self):
        """Test LazyDescriptor __get__ behavior."""
        class MockFund:
            def __init__(self, returns):
                self._returns = returns
                self._name = "MockFund"

        def mock_method(returns):
            return returns.mean()

        descriptor = LazyDescriptor(method=mock_method)
        mock_fund = MockFund(returns=pd.Series([1, 2, 3]))
        computed_result = descriptor.__get__(mock_fund, MockFund)()
        self.assertEqual(computed_result, 2)

        with self.assertRaises(FundError.MetricComputation):
            descriptor.__get__(mock_fund, MockFund)("invalid_arg")

if __name__ == "__main__":
    unittest.main()