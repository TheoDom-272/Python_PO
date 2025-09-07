"""
Fund management module for portfolio analysis.

This module provides classes for managing and analyzing investment funds,
including performance metrics calculation and composite fund operations.
"""
from functools import wraps
from inspect import signature
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional, Any
from modules.my_package.analysis import DescriptiveStats, FactorAnalysis
from modules.my_package.data_checks import DataChecks
from modules.my_package.exceptions import FundError, IncorrectInputType

class LazyDescriptor:
    """
    A descriptor that lazily evaluates fund metrics.

    This descriptor caches method results and handles dynamic method resolution
    for fund metrics calculations.

    Attributes:
        method: The calculation method to be lazily evaluated
        name: Name of the descriptor instance
    """

    def __init__(self, method):
        """Initialize the descriptor with a calculation method."""
        self.method = method
        self.name = None

    def __get__(self, obj, cls):
        """
        Get the method result, creating a closure over the fund returns.

        Args:
            obj: The Fund instance
            cls: The Fund class

        Returns:
            A function that will execute the method with the fund's returns

        Raises:
            FundError.MetricComputation: If an exception occurs while computing the metric.
        """
        if obj is None:
            return self

        @wraps(self.method)
        def wrapper(*args, **kwargs):
            try:
                return self.method(obj._returns, *args, **kwargs)
            except Exception as e:
                raise FundError.MetricComputation(
                    self.method.__name__, obj._name, details=str(e)
                )

        return wrapper

    def __set_name__(self, owner, name):
        """Set the descriptor name when it's assigned to a class."""
        self.name = name


class Fund(DescriptiveStats, FactorAnalysis):
    """
    A class representing an individual investment fund.

    Inherits analytical capabilities from DescriptiveStats and FactorAnalysis.

    Attributes:
        _name (str): Fund identifier
        _returns (pd.DataFrame): Fund returns data
        _freq (str): Data frequency ('d' for daily, etc.)
    """

    @DataChecks.validate_types
    def __init__(self, name: str, returns: pd.DataFrame, freq: str = 'd'):
        """
        Initialize a Fund instance.

        Args:
            name: Fund identifier
            returns: DataFrame containing fund returns
            freq: Data frequency, defaults to 'd' (daily)
        """
        DataChecks.check_unique_dataframe(returns)

        self._returns = returns
        self._freq = freq
        self._name = name

    @DataChecks.validate_types
    def __getattr__(self, name: str) -> callable:
        """
        Dynamically resolve and create metric calculation methods.

        Args:
            name: Name of the metric to calculate

        Returns:
            Callable method for calculating the requested metric

        Raises:
            AttributeError: If the metric method doesn't exist
        """
        full_name = f"calculate_{name.lower()}"
        method = getattr(DescriptiveStats, full_name, None) or getattr(FactorAnalysis, full_name, None)

        if method is None:
            raise AttributeError(f"'{self.__class__.__name__}' has no attribute '{name}'")

        lazy_prop = LazyDescriptor(method)
        setattr(self.__class__, name, lazy_prop)
        lazy_prop.__set_name__(self.__class__, name)
        return lazy_prop.__get__(self, self.__class__)

    def __repr__(self) -> str:
        """Return a string representation of the fund."""
        start = self._returns.index[0].strftime('%Y-%m-%d')
        end = self._returns.index[-1].strftime('%Y-%m-%d')
        return (f"{self._name}: periods={len(self._returns)}, "
                f"freq='{self._freq}', date_range='{start}' to '{end}'")


class CompositeFund:
    """
    A collection of Fund objects with aggregated analysis capabilities.

    Attributes:
        _funds (List[Fund]): Collection of Fund instances
        _benchmark (pd.DataFrame): Benchmark returns data
        _factors (pd.DataFrame): Factor returns data
        _freq (str): Data frequency

    Raises:
        IncorrectInputType: If the `funds` argument is not a list of `Fund` instances,
                             or if `freq` is not a string,
                             or if any of the `benchmark`, `factors`, or `riskfree` are not valid DataFrames.
        ValueError: If any invalid or empty DataFrame is passed for `benchmark`, `factors`, or `riskfree`.
    """

    def __init__(self, funds: List[Fund] = None,
                 benchmark: Optional[pd.DataFrame] = None,
                 factors: Optional[pd.DataFrame] = None,
                 riskfree: Optional[pd.DataFrame] = None,
                 freq: str = 'd'):
        """Initialize a CompositeFund instance."""
        # Exceptions check
        for _ in (DataChecks.check_unique_dataframe(x) for x in [benchmark, factors, riskfree] if
                  isinstance(x, pd.DataFrame)):
            pass
        if funds is not None:
            if isinstance(funds, list):
                for fund in funds:
                    if not isinstance(fund, Fund):
                        raise IncorrectInputType(input_type=type(fund), required_type="Fund")
            else:
                raise IncorrectInputType(input_type=type(funds), required_type="list")
        if not isinstance(freq, str):
            raise IncorrectInputType(input_type=type(freq), required_type=str)

        self._funds = funds or []
        self._freq = freq
        self._factors = factors if factors is not None else pd.DataFrame()
        self._benchmark = benchmark if benchmark is not None else pd.DataFrame()
        self._riskfree = riskfree if riskfree is not None else pd.DataFrame()

    @DataChecks.validate_types
    def __add__(self, fund: Fund) -> 'CompositeFund':
        """Add a fund to the collection."""
        if fund in self._funds:
            raise FundError.FundAlreadyExists(fund._name)
        print(f"\nAdding {fund._name} ...")
        self._funds.append(fund)
        return self

    @DataChecks.validate_types
    def __sub__(self, fund: Fund) -> 'CompositeFund':
        """Remove a fund from the collection."""
        if fund not in self._funds:
            raise FundError.FundNotFound(fund._name)
        print(f"\nRemoving {fund._name} ...")
        self._funds.remove(fund)
        return self

    def __len__(self) -> int:
        """Return the number of funds in the collection."""
        return len(self._funds)

    def __repr__(self) -> str:
        """Return a string representation of the composite fund."""
        return f"CompositeFund with {len(self._funds)} funds: {self.funds_names}"

    @property
    def funds_names(self) -> List[str]:
        """Get the list of fund names in the collection."""
        return [fund._name for fund in self._funds]

    @DataChecks.validate_types
    def _compute_metric(self, fund: Fund, metric: str) -> Any:
        """
        Compute a specific metric for a fund.

        Args:
            fund: Fund instance to analyze
            metric: Name of the metric to compute

        Returns:
            Computed metric result

        Raises:
            ValueError: If the metric is not available
            Exception: If a specific argument was missing or compute method failed
        """
        if not hasattr(fund, metric):
            raise ValueError(f"Metric '{metric}' is not available in the Fund class.")

        metric_method = getattr(fund, metric)

        sig = signature(metric_method)

        kwargs = {}
        param_mapping = {
            "df_bench": self._benchmark,
            "freq": self._freq,
            "df_rf": self._riskfree,
            "x": self._factors
        }
        kwargs.update({name: value for name, value in param_mapping.items()
                       if name in sig.parameters})

        try:
            return metric_method(**kwargs)
        except Exception as e:
            raise FundError.MetricComputation(metric, fund._name, details=str(e))

    def display_metrics(self, metrics: List[str]) -> Tuple[pd.DataFrame, Dict[str, pd.DataFrame]]:
        """
        Calculate and display metrics for all funds.

        Args:
            metrics: List of metric names to compute

        Returns:
            Tuple containing:
                - DataFrame of single-value metrics
                - Dictionary of time series metrics

        Raises:
            IncorrectInputType: If the `metrics` argument is not a list of strings.
            FundError: If no values are computed for a given metric related to a fund.
            ValueError: If there is an issue with the metric computation or unexpected result format.
            Exception: Any other unexpected errors during the computation of the metrics.
        """
        if not isinstance(metrics, list):
            raise IncorrectInputType(input_type=type(metrics), input_dtype=str, required_type="list",
                                     required_dtype="str", d_type=False)

        result_data = []
        time_series_data = {metric.replace('_', ' ').title(): [] for metric in metrics if metric != 'rolling_regression'}

        for fund in self._funds:
            fund_result = {"Fund": fund._name}

            for metric in metrics:
                result = self._compute_metric(fund, metric)
                metric = metric.replace('_', ' ').title()

                if isinstance(result, pd.DataFrame):
                    if len(result) > 1:
                        renamed_result = result.rename(columns={result.columns[0]: fund._name})
                        time_series_data[metric].append(renamed_result)
                    else:
                        fund_result[metric] = result.iloc[0, 0]

                elif isinstance(result, dict):
                    for df_result in result.values():
                        if isinstance(df_result, pd.DataFrame):
                            for name in df_result.columns:
                                if df_result.shape[0] > 1:
                                    series = df_result[[name]].rename(columns={name: fund._name})
                                    if name in time_series_data:
                                        time_series_data[name].append(series)
                                    else:
                                        time_series_data[name] = [series]
                                else:
                                    fund_result[name] = df_result[[name]].iloc[0, 0]
                        else:
                            raise IncorrectInputType(input_type=type(df_result), input_dtype=None, required_type="DataFrame",
                                                    required_dtype=None, d_type=True)
                else:
                    raise FundError(f"\nNo values computed for the {metric} related to {fund._name} for this type ({type(result)}).")

            result_data.append(fund_result)

        time_series_dict = {
            stat_name: pd.concat(data_frames, axis=1)
            for stat_name, data_frames in time_series_data.items()
            if data_frames
        }

        result_data = pd.DataFrame(result_data)
        result_data.set_index(result_data.columns[0], inplace=True)
        return result_data, time_series_dict

    @staticmethod
    def from_dataframe(df: pd.DataFrame, funds: List[str],
                       benchmark: str, riskfree: str,
                       factors: List[str], freq: str = "d") -> "CompositeFund":
        """
        Create a CompositeFund from a DataFrame.

        Args:
            df: DataFrame containing all returns data
            funds: List of fund names
            benchmark: Name of benchmark column
            factors: List of factor names
            freq: Data frequency

        Returns:
            CompositeFund instance

        Raises:
            IncorrectInputType: If input argument data is invalid
        """
        DataChecks.check_unique_dataframe(df)
        for arg in [funds, factors]:
            if not isinstance(arg, list):
                raise IncorrectInputType(input_type=type(arg), input_dtype=str, required_type="list",
                                         required_dtype="str", d_type=False)

        dfb = df[[benchmark]]
        dff = df[factors]
        drf = df[[riskfree]]

        composite_fund = CompositeFund(benchmark=dfb, factors=dff, riskfree=drf, freq=freq)
        for fund in funds:
            composite_fund += Fund(name=fund, returns=df[[fund]], freq=freq)

        return composite_fund

# Exemple of class execution
if __name__ == "__main__":
    # Generate synthetic data
    dates = pd.date_range(start="2020-01-01", periods=300, freq="D")
    dates.name = 'date'

    funds_data = pd.DataFrame({
        "JPMorgan": np.random.normal(0.001, 0.02, size=300),
        "AQR": np.random.normal(0.0015, 0.025, size=300),
        "Schroder": np.random.normal(0.0005, 0.015, size=300)
    }, index=dates)

    df_bench = pd.DataFrame({"Market": np.random.normal(0.001, 0.02, size=300)}, index=dates)
    factors_data = pd.DataFrame({
        "HML": np.random.normal(0.001, 0.02, size=300),
        "QMJ": np.random.normal(0.001, 0.025, size=300),
        "Momentum": np.random.normal(0.001, 0.015, size=300),
        "RF": np.random.normal(0.001, 0.018, size=300)
    }, index=dates)

    returns_data = pd.concat([funds_data, df_bench, factors_data], axis=1)

    funds = ["JPMorgan", "AQR", "Schroder"]
    benchmark = "Market"
    riskfree = "RF"
    factors = ["HML", "QMJ", "Momentum", "RF"]
    metrics = ["rolling_sortino_ratio","excess_return","beta", "beta_up", "tracking_error"]

    composite_fund = CompositeFund.from_dataframe(df=returns_data, funds=funds, benchmark=benchmark,riskfree=riskfree,
                                                  factors=factors)

    single_metrics, series_metrics = composite_fund.display_metrics(metrics)
    print("\nSingle Metrics:")
    print(single_metrics)
    print("\nSeries Metrics:")
    print(series_metrics)

    print(f"\nInitial CompositeFund contains {len(composite_fund)} funds.")
    print(f"Funds: {composite_fund.funds_names}")

    # Generate returns for a new fund "Vanguard"
    vanguard_returns = pd.DataFrame({
        "Vanguard": np.random.normal(0.0012, 0.018, size=300)
    }, index=dates)

    # Add Vanguard to the existing CompositeFund
    vanguard_fund = Fund(name="Vanguard", returns=vanguard_returns, freq="d")
    composite_fund += vanguard_fund

    # Verify the addition
    print(f"\nAfter adding Vanguard, CompositeFund contains {len(composite_fund)} funds.")
    print(f"Funds: {composite_fund.funds_names}")

    # Test metrics after addition
    single_metrics, series_metrics = composite_fund.display_metrics(metrics)

    print("\nSingle Metrics computed for CompositeFund:")
    print(single_metrics)