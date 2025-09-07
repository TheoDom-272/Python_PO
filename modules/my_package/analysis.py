import math
import numpy as np
import pandas as pd
import statsmodels.api as sm
from typing import Union, Literal

from modules.my_package.exceptions import FinancialAssetError
from modules.my_package.data_checks import DataChecks

class DescriptiveStats(FinancialAssetError):
    """
    A class for calculating various descriptive statistics for financial returns data.

    This class includes methods to calculate common performance metrics such as
    Sharpe ratio, Sortino ratio, maximum drawdown, tracking error, and beta, among others.
    These methods offer valuable insights into risk-adjusted returns, downside risk, and
    volatility relative to a benchmark.

    Methods
    -------
    calculate_sharpe_ratio(df_ret: pd.DataFrame, df_rf: pd.DataFrame, freq: str = 'd') -> pd.DataFrame:
        Calculate the Sharpe ratio of a portfolio compared to a risk-free rate.

    calculate_rolling_sharpe_ratio(df_ret: pd.DataFrame, df_rf: pd.DataFrame, freq: str = 'd', window: int = 252) -> pd.DataFrame:
        Calculate the rolling Sharpe ratio over a specified window of time.

    calculate_sortino_ratio(df_ret: pd.DataFrame, df_rf: pd.DataFrame, freq: str = 'd') -> pd.DataFrame:
        Calculate the Sortino ratio, a variation of the Sharpe ratio that uses downside deviation.

    calculate_rolling_sortino_ratio(df_ret: pd.DataFrame, df_rf: pd.DataFrame, freq: str = 'd', window: int = 252) -> pd.DataFrame:
        Calculate the rolling Sortino ratio over a specified window of time.

    calculate_excess_return(df_ret: pd.DataFrame, df_bench: pd.DataFrame) -> pd.DataFrame:
        Calculate the excess return of a portfolio compared to a benchmark.

    calculate_total_excess_return(df_ret: pd.DataFrame, df_bench: pd.DataFrame) -> pd.DataFrame:
        Calculate the total excess return of a portfolio compared to a benchmark.

    calculate_annualized_excess_return(df_ret: pd.DataFrame, df_bench: pd.DataFrame, freq: str = 'd') -> pd.DataFrame:
        Calculate the annualized excess return of a portfolio compared to a benchmark.

    calculate_max_drawdown(df_ret: pd.DataFrame) -> pd.DataFrame:
        Calculate the Maximum Drawdown (MDD) of a portfolio.

    calculate_max_relative_drawdown(df_ret: pd.DataFrame, df_bench: pd.DataFrame) -> pd.DataFrame:
        Calculate the maximum relative drawdown between a portfolio and a benchmark.

    calculate_tracking_error(df_ret: pd.DataFrame, df_bench: pd.DataFrame, freq: str = 'd', annualized: bool = True) -> pd.DataFrame:
        Calculate the tracking error between a portfolio and a benchmark.

    calculate_beta(df_ret: pd.DataFrame, df_bench: pd.DataFrame) -> pd.DataFrame:
        Calculate beta of portfolio(s) compared to a single benchmark.

    calculate_beta_up(df_ret: pd.DataFrame, df_bench: pd.DataFrame, condition: str = 'up') -> pd.DataFrame:
        Calculate conditional beta (up or down beta) of a portfolio compared to a benchmark.

    calculate_beta_down(df_ret: pd.DataFrame, df_bench: pd.DataFrame) -> pd.DataFrame:
        Calculate down beta of a portfolio compared to a benchmark.
    """

    @staticmethod
    @DataChecks.validate_types
    def calculate_return(*args: Union[int, float, pd.DataFrame], method: str = 'simple') -> Union[float, pd.DataFrame]:

        """
        Calculate the return based on provided price values or a series of prices.

        Parameters
        ----------
        *args : numeric or pd.DataFrame
            - If two numeric values are provided, computes either 'simple' or 'log'
              return between them.
            - If a pd.DataFrame is provided, computes consecutive 'simple' or 'log'
              returns over the list. The DataFrame must contain at least one column,
              with one named 'price' containing only positive prices.

        method : str, optional
            Specifies the type of return to calculate: 'simple' or 'log'. Default is 'simple'.

        Returns
        -------
        float or pd.DataFrame
            - If two numeric values are provided, returns the calculated return as a float.
            - If a DataFrame is provided, returns the calculated returns for each consecutive price pair in a DataFrame.

        Raises
        ------
        FinancialAssetError
            If input values are invalid, such as:
            - Zero or negative prices (InvalidPriceError).
            - DataFrame not containing a 'price' column (MissingPriceColumnError).
            - Invalid method specified (InvalidMethodError).
        """

        if len(args) == 2 and all(isinstance(arg, (int, float)) for arg in args):

            initial_value, final_value = args
            if initial_value <= 0 or final_value <= 0:
                raise FinancialAssetError.InvalidPriceError(price=initial_value if initial_value <= 0 else final_value)

            if method == 'simple':
                return final_value / initial_value - 1
            elif method == 'log':
                return math.log(final_value / initial_value)
            else:
                raise FinancialAssetError.InvalidMethodError(method)

        elif len(args) == 1 and isinstance(args[0], pd.DataFrame):

            df = args[0]

            # Column checks
            if df.shape[1] < 1:
                 raise ValueError("DataFrame must have at least one column, including a 'price' column.")
            if 'price' not in df.columns:
                 raise FinancialAssetError.MissingPriceColumnError()

            # Check if there is at least 2 prices
            if df.shape[0] < 2:
                raise ValueError("price list must contain at least 2 prices.")

            # Check if prices are positive
            if (df <= 0).any().iloc[0]:
                raise FinancialAssetError.InvalidPriceError(price=df[df <= 0].iloc[0, :])

            # Calculate returns using shift() for consecutive price pairs
            if method == 'simple':
                returns = (df / df.shift(1) - 1)
                df_returns = pd.DataFrame(returns)

            elif method == 'log':
                returns = np.log(df / df.shift(1))
                df_returns = pd.DataFrame(returns)
            else:
                raise FinancialAssetError.InvalidMethodError(method)

            return df_returns

        else:
            raise ValueError("Invalid arguments provided.")

    @classmethod
    @DataChecks.validate_types
    def calculate_cumulative_performance(cls, df: pd.DataFrame, prices_or_rets: str = 'rets') -> pd.DataFrame:
        """
        Calculate the cumulative performance based on returns or prices provided.

        Parameters
        ----------
        df : pd.DataFrame
            A DataFrame with at least one column.
        prices_or_rets: string
            A string specifying if the df contains prices or returns

        Returns
        -------
        pd.DataFrame
            The original DataFrame with an additional 'cumulative_return' column.

        Raises
        ------
        FinancialAssetError
            - MissingPriceColumnError if 'price' column is missing and 'return' is also missing.
            - InvalidPriceError if price values are invalid (zero or negative).
            - ValueError if DataFrame does not contain required columns.
        """

        if prices_or_rets == 'prices':
            df_rets = cls.calculate_return(df, method='simple')
            cumulative_return = (1 + df_rets).cumprod() - 1
        elif prices_or_rets == 'rets':
            cumulative_return = (1 + df).cumprod() - 1

        return cumulative_return

    @staticmethod
    @DataChecks.validate_types
    def calculate_annualized_performance(
            df: pd.DataFrame,
            freq: str = 'd',
            prc_or_ret: Literal['prices', 'rets'] = 'rets',
            geo_or_arith: Literal['geo', 'arith'] = 'geo',
            ret_log: bool = False
    ) -> pd.DataFrame:
        """
        Calculate annualized performance based on a series of prices or returns.

        Parameters
        ----------
        df : pd.DataFrame
            DataFrame of prices or returns.
        freq : Literal['d', 'w', 'm', 'y']
            Frequency of data ('d' for daily, 'w' for weekly, 'm' for monthly, 'y' for yearly).
        prc_or_ret : Literal['prices', 'rets']
            Indicates if the input is prices ('prices') or returns ('rets').
        geo_or_arith : Literal['geo', 'arith']
            For prices, calculate geometric ('geo') or arithmetic ('arith') returns.
        ret_log : bool
            If True, assumes the input returns are log returns.

        Returns
        -------
        float
            Annualized return.
        """
        # Validate the structure of the DataFrame
        DataChecks.check_unique_dataframe(df)

        if (df.iloc[0] == 0).any():
            raise ZeroDivisionError("The first row of the DataFrame contains a zero, which is not allowed.")

        if prc_or_ret not in ['prices', 'rets']:
            raise ValueError(f"Invalid value for 'prc_or_ret': {prc_or_ret}. Expected 'prices' or 'rets'.")


        freq_map = {'d': 252, 'w': 52, 'm': 12, 'y': 1}

        # Validate frequency
        if freq not in freq_map:
            raise ValueError(f"Invalid frequency: '{freq}'. Supported values are {list(freq_map.keys())}.")

        freq_int = freq_map[freq]

        # Handle calculations for prices or returns
        size = df.shape[0] - 1
        if prc_or_ret == 'prices':
            if geo_or_arith == 'geo':
                annualized_ret = (df.iloc[size, :] / df.iloc[0, :]) ** (freq_int / size) - 1
            elif geo_or_arith == 'arith':
                annualized_ret = (df.iloc[size, :] / df.iloc[0, :] - 1) * (freq_int / size)
        elif prc_or_ret == 'rets':
            if not ret_log:
                annualized_ret = (np.cumprod(1 + df).iloc[size,:]) ** (freq_int / size) - 1
            else:
                mean_log_ret = np.mean(df)
                annualized_ret = np.exp(mean_log_ret * freq_int) - 1

        annualized_ret.index = ['annualized perf']
        if isinstance(annualized_ret,pd.DataFrame):
            annualized_ret.columns = df.columns
        else:
            annualized_ret.name = df.columns[0]
        return annualized_ret if isinstance(annualized_ret,pd.DataFrame) else pd.DataFrame(annualized_ret,dtype=float)

    @staticmethod
    @DataChecks.validate_types
    def calculate_volatility(df_ret: pd.DataFrame, freq: str, pct: bool = False, downside: bool = False) -> pd.DataFrame:
        """
              Calculate the volatility of a given dataset.

              This method computes the volatility of a dataframe of returns or prices based on the specified frequency and
              whether the calculation should be for downside volatility. It returns the annualized volatility, adjusting for
              the specified frequency (daily, weekly, monthly, or yearly). The result can be expressed as a percentage or a
              raw decimal, depending on the `pct` flag.

              Parameters
              ----------
              df_ret : pd.DataFrame
                  A DataFrame containing numeric data (prices or returns). The DataFrame should have at least two rows.
              freq : str
                  The frequency of the data. It can be one of the following: 'd' for daily, 'w' for weekly, 'm' for monthly,
                  or 'y' for yearly.
              pct : bool, optional
                  If True, the result will be expressed as a percentage. Default is False.
              downside : bool, optional
                  If True, the volatility is calculated based only on negative returns (downside volatility). Default is False.

              Returns
              -------
              float
                  The calculated volatility, either as a percentage or a raw decimal.

              Raises
              ------
              FinancialAssetError.IncorrectInputType
                  If any input argument is of an incorrect type.
              FinancialAssetError.NotEnoughData
                  If the DataFrame has fewer than two rows.
              ValueError
                  If the frequency is not one of 'd', 'w', 'm', or 'y'.

              Notes
              -----
              The volatility is calculated using the standard deviation of the data, scaled by the square root of the number of
              periods in a year corresponding to the provided frequency (252 for daily, 52 for weekly, 12 for monthly, 1 for yearly).
              If the `downside` flag is set to True, only negative values in the data are considered for the calculation.
              """
        # Validate the structure of the DataFrame
        DataChecks.check_unique_dataframe(df_ret)

        # Input check: freq must be a string and one of 'd', 'w', 'm', or 'y'
        if not isinstance(freq, str) or freq not in ['d', 'w', 'm', 'y']:
            raise FinancialAssetError.IncorrectInputType(input_type=type(freq), required_type=str) if not isinstance(
                freq, str) else ValueError("freq must be either 'd', 'w', 'm', or 'y'")

        freq_map = {'d': 252, 'w': 52, 'm': 12, 'y': 1}
        freq_int = freq_map.get(freq)

        if downside:
            downside_volatility = np.std(df_ret[df_ret < 0], axis=0) * np.sqrt(freq_int) * (100 if pct else 1)
            downside_volatility.index = ["downside volatility"]
            if isinstance(downside_volatility,pd.DataFrame):
                downside_volatility.name = df_ret.columns
            return downside_volatility if isinstance(downside_volatility,pd.DataFrame) else pd.DataFrame(downside_volatility,dtype=float,columns=[df_ret.columns[0]])
        else:
            volatility = np.std(df_ret, axis=0) * np.sqrt(freq_int) * (100 if pct else 1)
            volatility.index = ["volatility"]
            if isinstance(volatility,pd.DataFrame):
                volatility.columns = df_ret.columns
            return volatility if isinstance(volatility,pd.DataFrame) else pd.DataFrame(volatility,dtype=float,columns=[df_ret.columns[0]])

    @classmethod
    @DataChecks.validate_types
    def calculate_downside_volatility(cls,df_ret: pd.DataFrame, freq: str) -> pd.DataFrame:
        """
                Calculate the downside volatility of a given dataset.

                This method computes the downside volatility of a dataframe of returns or prices. It uses the `calculate_volatility`
                method to calculate the volatility, but only considers negative returns for the calculation of downside volatility.
                The result is annualized based on the specified frequency (daily, weekly, monthly, or yearly).

                Parameters
                ----------
                df_ret : pd.DataFrame
                    A DataFrame containing numeric data (prices or returns). The DataFrame should have at least two rows.
                freq : str
                    The frequency of the data. It can be one of the following: 'd' for daily, 'w' for weekly, 'm' for monthly,
                    or 'y' for yearly.

                Returns
                -------
                pd.DataFrame
                    A DataFrame containing the calculated downside volatility.

                Raises
                ------
                FinancialAssetError.IncorrectInputType
                    If any input argument is of an incorrect type.
                FinancialAssetError.NotEnoughData
                    If the DataFrame has fewer than two rows.
                ValueError
                    If the frequency is not one of 'd', 'w', 'm', or 'y'.

                Notes
                -----
                The downside volatility is calculated using the standard deviation of only the negative values in the dataset,
                annualized based on the provided frequency. The volatility is expressed as a decimal unless specified otherwise.
                """
        return cls.calculate_volatility(df_ret,freq,downside=True)

    @staticmethod
    @DataChecks.validate_types
    def calculate_sharpe_ratio(df_ret: pd.DataFrame, df_rf: pd.DataFrame, freq: str = 'd',
                               spec: str = 'sharpe') -> pd.DataFrame:
        """
        Calculate the Sharpe or Sortino (with external cls method) ratio for a given dataset of returns.

        This method computes either the Sharpe ratio or the Sortino ratio based on the specified frequency and
        the choice between Sharpe or Sortino. The result is calculated annually, adjusted for the specified frequency
        (daily, weekly, monthly, or yearly).

        Parameters
        ----------
        df_ret : pd.DataFrame
            A DataFrame containing the asset returns. Each column represents a different asset, and each row represents a return for a specific period.

        df_rf : pd.DataFrame
            A DataFrame containing the risk-free rate returns, typically from a government bond or a similar asset.
            It should have the same number of rows as `df_ret`.

        freq : str, optional
            The frequency of the data. It can be one of the following: 'd' for daily, 'w' for weekly, 'm' for monthly, or 'y' for yearly.
            The default is 'd' (daily).

        spec : str, optional
            The specification for the ratio to be calculated. It can be either 'sharpe' for the Sharpe ratio or 'sortino' for the Sortino ratio.
            The default is 'sharpe'.

        Returns
        -------
        float
            The calculated Sharpe or Sortino ratio.

        Raises
        ------
        FinancialAssetError.IncorrectInputType
            If any input argument is of an incorrect type.
        ValueError
            If the two DataFrames do not have the same number of rows or if the `spec` is not 'sharpe' or 'sortino'.
        ZeroDivisionError
            If the standard deviation of returns is zero (i.e., division by zero in the calculation).

        Notes
        -----
        - The Sharpe ratio is calculated as:
          Sharpe Ratio = (mean returns - mean risk-free rate) / (standard deviation of returns) * sqrt(N)
          where N is the number of periods in a year, based on the specified frequency.

        - The Sortino ratio is similar but uses the downside deviation (i.e., the standard deviation of negative returns)
          in place of the total standard deviation.

          Sortino Ratio = (mean returns - mean risk-free rate) / (downside deviation) * sqrt(N)

        - The frequency mapping for periods per year is as follows:
          - Daily ('d'): 252 periods in a year.
          - Weekly ('w'): 52 periods in a year.
          - Monthly ('m'): 12 periods in a year.
          - Yearly ('y'): 1 period in a year.
        """
        # Input check: freq must be a string and one of 'd', 'w', 'm', or 'y'
        if not isinstance(freq, str) or freq not in ['d', 'w', 'm', 'y']:
            raise FinancialAssetError.IncorrectInputType(input_type=type(freq), required_type=str)

        # Validate the structure of the DataFrames
        DataChecks.check_dataframe(df_ret, df_rf)

        # Check denominator
        if np.std(df_ret, axis=0).any() == 0:
            raise ZeroDivisionError

        # Input check
        if not isinstance(spec, str) or spec not in ['sharpe', 'sortino']:
            raise FinancialAssetError.IncorrectInputType(input_type=type(spec), required_type=str)

        freq_map = {'d': 252, 'w': 52, 'm': 12, 'y': 1}
        freq_int = freq_map.get(freq)

        if spec == 'sharpe':
            sr = (df_ret.mean().values - np.repeat(df_rf.mean(), df_ret.shape[1]).values) / np.std(df_ret,axis=0) * np.sqrt(freq_int)
            return sr if isinstance(sr,pd.DataFrame) else pd.DataFrame(sr)
        elif spec == 'sortino':
            downside_vol = np.std(df_ret[df_ret < 0], axis=0)
            sortino = (df_ret.mean().values - np.repeat(df_rf.mean(), df_ret.shape[1]).values) / downside_vol * np.sqrt(freq_int)
            return sortino if isinstance(sortino,pd.DataFrame) else pd.DataFrame(sortino)

    @classmethod
    @DataChecks.validate_types
    def calculate_rolling_sharpe_ratio(cls, df_ret: pd.DataFrame, df_rf: pd.DataFrame, freq: str = 'd') -> pd.DataFrame:
        """
            Calculate the rolling Sharpe ratio over a specified window.

            This method computes the rolling Sharpe ratio for a dataset of returns,
            allowing for a time-varying analysis of performance. The calculation is
            performed for each rolling window of size `window`.

            Parameters
            ----------
            df_ret : pd.DataFrame
                A DataFrame containing the asset returns. Each column represents a
                different asset, and each row represents a return for a specific period.

            df_rf : pd.DataFrame
                A DataFrame containing the risk-free rate returns. It should have
                the same index as `df_ret`.

            freq : str, optional
                The frequency of the data. It can be one of the following:
                'd' for daily, 'w' for weekly, 'm' for monthly, or 'y' for yearly.
                The default is 'd' (daily).

            Returns
            -------
            pd.DataFrame
                A DataFrame containing the rolling Sharpe ratio for each asset, with
                the same columns as `df_ret` and a reduced index based on the rolling
                window size.

            Notes
            -----
            - The rolling Sharpe ratio is computed using the same formula as the
              annualized Sharpe ratio, but applied to subsets of the data defined
              by the rolling window.
            """
        freq_map = {'d': 252, 'w': 52, 'm': 12, 'y': 1}
        window = freq_map.get(freq)

        rolling_sharpe = df_ret.rolling(window).apply(lambda x: cls.calculate_sharpe_ratio(pd.DataFrame(x), df_rf.loc[x.index], freq).values, raw = False)
        rolling_sharpe.dropna(how="all", inplace=True)
        return rolling_sharpe

    @classmethod
    @DataChecks.validate_types
    def calculate_sortino_ratio(cls,df_ret: pd.DataFrame, df_rf: pd.DataFrame, freq: str = 'd'):
        """
            Calculate the Sortino ratio for a given dataset of returns.

            This method computes the Sortino ratio, which is a variation of the
            Sharpe ratio that uses downside deviation instead of total standard deviation.

            Parameters
            ----------
            df_ret : pd.DataFrame
                A DataFrame containing the asset returns. Each column represents a
                different asset, and each row represents a return for a specific period.

            df_rf : pd.DataFrame
                A DataFrame containing the risk-free rate returns. It should have
                the same number of rows as `df_ret`.

            freq : str, optional
                The frequency of the data. It can be one of the following:
                'd' for daily, 'w' for weekly, 'm' for monthly, or 'y' for yearly.
                The default is 'd' (daily).

            Returns
            -------
            pd.DataFrame
                A DataFrame containing the Sortino ratio for each asset, with the
                same columns as `df_ret`.

            Notes
            -----
            - The Sortino ratio is calculated as:
              Sortino Ratio = (mean returns - mean risk-free rate) / (downside deviation) * sqrt(N)
              where N is the number of periods in a year, based on the specified frequency.

            - The downside deviation considers only the negative returns and
              measures their standard deviation.
            """
        return cls.calculate_sharpe_ratio(df_ret,df_rf,freq,'sortino')

    @classmethod
    @DataChecks.validate_types
    def calculate_rolling_sortino_ratio(cls, df_ret: pd.DataFrame, df_rf: pd.DataFrame, freq: str = 'd') -> pd.DataFrame:
        """
            Calculate the rolling Sortino ratio over a specified window.

            This method computes the rolling Sortino ratio for a dataset of returns,
            allowing for a time-varying analysis of downside risk-adjusted performance.
            The calculation is performed for each rolling window of size `window`.

            Parameters
            ----------
            df_ret : pd.DataFrame
                A DataFrame containing the asset returns. Each column represents a
                different asset, and each row represents a return for a specific period.

            df_rf : pd.DataFrame
                A DataFrame containing the risk-free rate returns. It should have
                the same index as `df_ret`.

            freq : str, optional
                The frequency of the data. It can be one of the following:
                'd' for daily, 'w' for weekly, 'm' for monthly, or 'y' for yearly.
                The default is 'd' (daily).

            window : int, optional
                The size of the rolling window in terms of periods. The default is 252.

            Returns
            -------
            pd.DataFrame
                A DataFrame containing the rolling Sortino ratio for each asset, with
                the same columns as `df_ret` and a reduced index based on the rolling
                window size.

            Notes
            -----
            - The rolling Sortino ratio is computed using the same formula as the
              annualized Sortino ratio, but applied to subsets of the data defined
              by the rolling window.

            - The downside deviation is recalculated for each rolling window and
              used in the Sortino ratio computation.
            """
        freq_map = {'d': 252, 'w': 52, 'm': 12, 'y': 1}
        window = freq_map.get(freq)

        rolling_sortino = df_ret.rolling(window).apply(lambda x: cls.calculate_sharpe_ratio(pd.DataFrame(x), df_rf.loc[x.index], freq,'sortino').values, raw = False)
        rolling_sortino.dropna(how="all", inplace=True)
        return rolling_sortino

    @staticmethod
    @DataChecks.validate_types
    def calculate_excess_return(df_ret: pd.DataFrame, df_bench: pd.DataFrame) \
            -> pd.DataFrame:
        """
        Calculate the excess return of a portfolio compared to a benchmark.
        Used formula for excess returns: excess_return_t = portfolio_return_t - benchmark_return_t

        Parameters
        ----------
        df_ret : pd.DataFrame
            DataFrame containing portfolio returns.
        df_bench : pd.DataFrame
            DataFrame containing benchmark returns.

        Returns
        -------
        pd.DataFrame
            DataFrame containing excess returns.
        """
        # Validate the structure of the DataFrames
        DataChecks.check_dataframe(df_ret, df_bench)

        excess_return = pd.DataFrame(index=df_ret.index,columns=df_ret.columns, dtype=float)

        # Calculate excess return
        for asset in df_ret.columns:
            excess_return.loc[:,asset] = df_ret[asset] - df_bench.iloc[:,0]

        return excess_return if isinstance(excess_return,pd.DataFrame) else pd.DataFrame(excess_return)

    @classmethod
    @DataChecks.validate_types
    def calculate_total_excess_return(cls, df_ret: pd.DataFrame,
                                      df_bench: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate the total excess return of a portfolio compared to a benchmark.
        Formula for total excess return:
        - First, compute excess returns: excess_return_t = portfolio_return_t - benchmark_return_t
        - Then, calculate cumulative performance of the excess returns using the cumulative perf method via formula :
          cumulative_excess_return = (1 + excess_return).cumprod() - 1

        Parameters
        ----------
        df_ret : pd.DataFrame
            DataFrame containing portfolio returns.
        df_bench : pd.DataFrame,
            DataFrame containing benchmark returns.

        Returns
        -------
        pd.DataFrame
            DataFrame containing total excess returns.
        """
        excess_return = cls.calculate_excess_return(df_ret, df_bench)
        ter = cls.calculate_cumulative_performance(excess_return).iloc[-1,:]
        ter.index = ["total excess return"]
        if isinstance(ter,pd.Series):
            ter.name = df_ret.columns[0]
        else:
            ter.columns = df_ret.columns
        return ter if isinstance(ter,pd.DataFrame) else pd.DataFrame(ter,dtype=float)

    @classmethod
    @DataChecks.validate_types
    def calculate_annualized_excess_return(cls, df_ret: pd.DataFrame,
                                           df_bench: pd.DataFrame,
                                           freq: str = 'd') -> pd.DataFrame:
        """
        Calculate the annualized excess return of a portfolio compared to a benchmark.
        Formula for annualized excess return:
        - First, compute excess returns: excess_return_t = portfolio_return_t - benchmark_return_t
        - Then, apply the annualized performance formula to the excess returns

        Parameters
        ----------
        df_ret : pd.DataFrame
            DataFrame containing portfolio returns.
        df_bench : pd.DataFrame,
            DataFrame containing benchmark returns.
        freq : str
            Frequency of data ('d' for daily, 'w' for weekly, 'm' for monthly, 'y' for yearly).

        Returns
        -------
        pd.DataFrame
            DataFrame containing annualized excess returns for each column.
        """

        annualized_er = cls.calculate_annualized_performance(cls.calculate_excess_return(df_ret, df_bench),freq=freq)
        annualized_er.index = ["annualized excess return"]
        return annualized_er

    @staticmethod
    def calculate_max_drawdown(df_ret: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate the Maximum Drawdown (MDD) of a fund.

        Parameters:
        -----------
        df_ret : pd.DataFrame
            DataFrame containing performance data with columns of returns.

        Returns:
        --------
        float
            Maximum Drawdown as a percentage
         """
        # Validate the structure of the DataFrame
        DataChecks.check_unique_dataframe(df_ret)

        max_drawdowns = pd.DataFrame(dtype=float)

        for column in df_ret:

            # Calculate cumulative returns
            cumulative_returns = (1 + df_ret[column]).cumprod()

            # Calculate running maximum
            running_max = cumulative_returns.cummax()

            # Calculate drawdown
            drawdown = (cumulative_returns - running_max) / running_max

            # Find the maximum drawdown
            max_drawdowns[column] = [drawdown.min()]

            max_drawdowns.index = ["max drawdown"]
        return max_drawdowns


    @classmethod
    def calculate_max_relative_drawdown(cls, df_ret: pd.DataFrame,
                                        df_bench: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate the maximum relative drawdown between a portfolio and its benchmark.

        Parameters:
        -----------
        df_ret : pd.DataFrame
            DataFrame containing portfolio returns.
        df_bench : pd.DataFrame,
            DataFrame containing benchmark returns.
        Returns:
        --------
        pd.DataFrame
            Maximum relative drawdown as a percentage.
        """
        # Validate the structure of the DataFrames
        DataChecks.check_dataframe(df_ret,df_bench)

        # Calculate excess returns first
        excess_returns = cls.calculate_excess_return(df_ret, df_bench)

        # Compute cumulative excess returns
        cumulative_excess_returns = (1 + excess_returns).cumprod()

        # Compute running maximum of cumulative excess returns
        running_max = cumulative_excess_returns.cummax()

        # Calculate relative drawdown
        relative_drawdown = ((cumulative_excess_returns - running_max) / running_max).min()

        if isinstance(relative_drawdown,pd.Series):
            relative_drawdown.name = df_ret.columns[0]
            relative_drawdown.index = ["max relative drawdown"]
        else:
            relative_drawdown.T
            relative_drawdown.columns = df_ret.columns
            relative_drawdown.index = ["max relative drawdown"]
        return relative_drawdown if isinstance(relative_drawdown,pd.DataFrame) else pd.DataFrame(relative_drawdown,dtype=float)

    @staticmethod
    @DataChecks.validate_types
    def calculate_tracking_error(df_ret: pd.DataFrame,
                                 df_bench: pd.DataFrame,
                                 freq: str = 'd',
                                 annualized: bool = True) -> pd.DataFrame:
        """
        Calculate the tracking error between a portfolio and its benchmark.
        Tracking error is defined (as a proxy) as the standard deviation of the difference
        between portfolio and benchmark returns.

        Parameters
        ----------
        df_ret : pd.DataFrame
            DataFrame containing portfolio returns.
        df_bench : pd.DataFrame
            DataFrame containing benchmark returns.
        freq : str, optional
            Frequency of data ('d' for daily, 'w' for weekly, 'm' for monthly, 'y' for yearly).
            Default is 'd' (daily).
        annualized : bool, optional
            Whether to annualize the tracking error. Default is True.

        Returns
        -------
        pd.DataFrame
            DataFrame containing tracking error values for each column.

        Raises
        ------
        FinancialAssetError.IncorrectInputType
            If any input argument is of an incorrect type.
        """
        # Validate the structure of the DataFrames
        DataChecks.check_dataframe(df_ret,df_bench)

        # Check frequency validity
        freq_map = {'d': 252, 'w': 52, 'm': 12, 'y': 1}
        if not isinstance(freq, str) or freq not in freq_map:
            raise FinancialAssetError.IncorrectInputType(input_type=type(freq), required_type=str) if not (
                isinstance(freq, str)) else ValueError("freq must be either 'd', 'w', 'm', or 'y'")

        tracking_errors = pd.DataFrame(index=['tracking error'], columns=df_ret.columns,dtype=float)

        for asset in df_ret.columns:
            return_differences = df_ret[asset] - df_bench.iloc[:,0]

            tracking_error = np.std(return_differences, axis=0)

            if annualized:
                tracking_error = tracking_error * np.sqrt(freq_map[freq])

            tracking_errors.loc['tracking error',asset] = tracking_error

        return tracking_errors

    @staticmethod
    def calculate_beta(df_ret: pd.DataFrame,
                       df_bench: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate beta of portfolio(s) compared to a single benchmark.

        Parameters
        ----------
        df_ret : pd.DataFrame
            DataFrame containing portfolio returns (columns = different assets).
        df_bench : pd.DataFrame
            DataFrame containing a single benchmark return (one column).

        Returns
        -------
        pd.DataFrame
            DataFrame where each row corresponds to an asset and contains its beta.
        """
        # Validate the structure of the DataFrames
        DataChecks.check_dataframe(df_ret,df_bench)

        # Initialiser un DataFrame pour les betas
        betas = pd.DataFrame(index=['beta'], columns=df_ret.columns)

        for asset in df_ret.columns:
            # Calcul covariance et variance
            covariance = np.cov(df_ret[asset], df_bench.iloc[:,0])[0, 1]
            variance = np.var(df_bench.iloc[:,0])

            # Calcul du beta
            betas.loc['beta',asset] = covariance / variance if variance != 0 else np.nan

        return betas

    @classmethod
    @DataChecks.validate_types
    def calculate_beta_up(cls,df_ret: pd.DataFrame,
                                   df_bench: pd.DataFrame,
                                   condition: str = 'up') -> pd.DataFrame:
        """
        Calculate conditional beta (up or down beta) of a portfolio compared to a benchmark.

        Parameters
        ----------
        df_ret : pd.DataFrame
            DataFrame containing portfolio returns.
        df_bench : pd.DataFrame
            DataFrame containing benchmark returns.
        condition : str, optional
            'up' for up beta (benchmark returns > 0)
            'down' for down beta (benchmark returns < 0)
            Default is 'up'.

        Returns
        -------
        pd.DataFrame
            DataFrame containing conditional beta values for each column.

        Raises
        ------
        ValueError
            If condition is not 'up' or 'down'.
        """
        # Validate the structure of the DataFrames
        DataChecks.check_dataframe(df_ret,df_bench)

        if condition not in ['up', 'down']:
            raise FinancialAssetError.IncorrectInputType(input_type=type(condition), required_type=str) \
                if not isinstance(condition, str) else ValueError("condition must be either 'up' or 'down'")

        if condition == 'up':
            mask = df_bench[df_bench.columns[0]] > 0
        else:  # condition == 'down'
            mask = df_bench[df_bench.columns[0]] < 0

        # Calling the class beta calculation function with the adjusted returns
        beta = cls.calculate_beta(df_ret[mask],df_bench[mask])
        beta.index = ["beta " + condition]
        return beta

    @classmethod
    def calculate_beta_down(cls,df_ret: pd.DataFrame,df_bench: pd.DataFrame) -> pd.DataFrame:
        return cls.calculate_beta_up(df_ret,df_bench,'down')


class FactorAnalysis(DataChecks):
    """
    A class for performing customizable factor analysis functions.

    This class includes a method for calculating rolling window linear regression,
    which allows you to analyze the relationship between a dependent variable and
    one or more independent variables over a specified rolling window.

    Methods
    -------
    calculate_rolling_regression(y: pd.DataFrame,
                                 x: pd.DataFrame,
                                 freq: str = 'd',
                                 add_const: bool = True) -> dict
        Perform a rolling window linear regression and compute factor contributions.
    """

    @staticmethod
    @DataChecks.validate_types
    def calculate_rolling_regression(y: pd.DataFrame,
                                     x: pd.DataFrame,
                                     freq: str = 'd',
                                     add_const: bool = True) -> dict:
        """
        Perform a rolling window linear regression on the provided dataframes.

        This method computes a rolling Ordinary Least Squares (OLS) regression between the dependent variable
        (`y`) and the independent variables (`x`) over a specified window size. The function optionally adds a
        constant (intercept) to the independent variables. The results include the rolling regression coefficients,
        the variance of residuals, and the percentage contributions of the factors to the dependent variable.

        Parameters
        ----------
        y : pd.DataFrame
            A DataFrame containing the dependent variable. The index must be a datetime-like object, and the first
            column should contain numeric values. This represents the variable to predict (e.g., asset returns).

        x : pd.DataFrame
            A DataFrame containing the independent variables (factors). Each column must contain numeric values.
            These are the explanatory variables for the regression (e.g., market factors, economic indicators).

        freq : str, optional
            The frequency for the rolling window. This should be one of {'d', 'w', 'm', 'y'},
            where 'd' represents daily, 'w' weekly, 'm' monthly, and 'y' yearly data.
            Default is 'd' (daily).

        add_const : bool, optional
            Whether to include a constant (intercept) in the regression model. Default is True.

        Returns
        -------
        dict
            A dictionary with the following keys:

            - 'Rolling Regression Coefficients' : pd.DataFrame
                Contains the rolling regression coefficients for each window. This includes the optional constant
                column (if `add_const` is True) and excludes NaN values.

            - 'Mean Rolling Regression Coefficients' : pd.DataFrame
                Contains the mean rolling regression coefficients across all windows.

            - 'Factors Contributions' : pd.DataFrame
                Contains the percentage contributions of each factor to the dependent variable, including
                the idiosyncratic risk, with NaN values dropped.

            - 'Mean Factors Contributions' : pd.DataFrame
                Contains the mean percentage contributions of each factor to the dependent variable.

        Raises
        ------
        ValueError
            If `freq` is not one of the accepted values ('d', 'w', 'm', 'y') or if `add_const` is not a boolean.

        AssertionError
            If the structure of the input dataframes is invalid (e.g., incorrect index type, non-numeric columns).

        Notes
        -----
        - Ensure that `x` contains only numeric columns and that `y` contains one dependent variable as its first column.
        - The rolling regression is performed using the specified window size, starting from the `window`-th row
          of the data.
        - The residuals and their variance are computed for each window, and factor contributions are expressed
          as percentages of the dependent variable.
        - If `add_const` is True, a constant column is added to `x` before performing the regression.

        Example
        -------
        >>> y = pd.DataFrame({'returns': [0.01, 0.02, 0.03, 0.04, 0.05]},
        ...                   index=pd.date_range('2023-01-01', periods=5))
        >>> x = pd.DataFrame({'factor1': [1, 2, 3, 4, 5], 'factor2': [5, 4, 3, 2, 1]},
        ...                   index=pd.date_range('2023-01-01', periods=5))
        >>> result = calculate_rolling_regression(y, x, window=3, add_const=True)
        >>> result['Rolling Regression Coefficients']
        >>> result['Factors Contributions']
        """
        DataChecks.check_dataframe(x, y)

        # Input check: freq must be a string and one of 'd', 'w', 'm', or 'y'
        if not isinstance(freq, str) or freq not in ['d', 'w', 'm', 'y']:
            raise FinancialAssetError.IncorrectInputType(input_type=type(freq), required_type=str)

        freq_map = {'d': 252, 'w': 20, 'm': 24, 'y': 20}  # min nb of points required for rolling regression
        window = freq_map.get(freq)
        epsilon = 1e-6

        # Storing
        names = x.columns.tolist()  # Column name extraction
        df_rr_col_names = [name + " Coefficient" for name in names]
        df_rolling_regression = pd.DataFrame(np.nan, index=range(x.shape[0]), columns=df_rr_col_names,
                                             dtype=float)  # DataFrame creation
        df_rolling_regression.insert(0, 'date', pd.NaT)  # Insert 'date' column at the start

        df_contribution_col_names = ["Alpha Contribution"] + [name + " Contribution" for name in names] + [
            "Idiosyncratic Risk"]
        df_contribution = pd.DataFrame(np.full((y.shape[0], len(df_contribution_col_names)), np.nan), index=y.index,
                                       columns=df_contribution_col_names, dtype=float)
        df_contribution.index.name = 'date'

        # Constant for regression
        if add_const:
            x = sm.add_constant(x)
            df_rolling_regression.insert(loc=1, column='Alpha Coefficient', value=np.nan * len(df_rolling_regression))

        for i in range(window, x.shape[0]):
            # Slice
            x_window = x.iloc[i - window: i, :]
            y_window = y.iloc[i - window: i, 0].to_frame()
            model = sm.OLS(y_window, x_window, missing='drop').fit()
            date = y.index[i]
            b = pd.DataFrame(model.params).T

            # Compute residuals variance
            b_np = b.values
            x_window_np = x_window.values
            x_times_betas = b_np * x_window_np
            s = x_times_betas.sum(axis=1).reshape((x_window.shape[0], 1))
            y_window_np = y_window.values
            residuals = y_window_np - s

            # Store parameters
            b.insert(loc=0, column='date', value=date)
            b['date'] = pd.to_datetime(b['date'])
            df_rolling_regression.iloc[i] = b.iloc[0, :]

            # Computing factors' contribution to funds' returns
            factors_contribution = np.concatenate((x_times_betas, residuals), axis=1)
            factors_contribution_pct = np.divide(factors_contribution, y_window_np,
                                                 out=np.zeros_like(factors_contribution, dtype=float),
                                                 where=y_window_np >= epsilon) * 100
            factors_contribution_pct_mean = factors_contribution_pct.mean(axis=0)
            df_contribution.iloc[i, :] = factors_contribution_pct_mean

        df_rolling_regression.set_index(df_rolling_regression.iloc[:, 0], inplace=True)
        df_rolling_regression.drop(columns="date", inplace=True)
        df_contribution.dropna(how="all", inplace=True)
        df_rolling_regression.dropna(how="all", inplace=True)

        df_rolling_regression_mean = df_rolling_regression.mean()
        df_rolling_regression_mean = df_rolling_regression_mean.T if isinstance(df_rolling_regression_mean,
                                                                                pd.DataFrame) \
            else pd.DataFrame(df_rolling_regression_mean, dtype=float).T
        df_rolling_regression_mean.index = [y.columns[0]]
        df_rolling_regression_mean.columns = ["Mean " + factor for factor in df_rolling_regression.columns]

        df_contribution_mean = df_contribution.mean()
        df_contribution_mean = df_contribution_mean.T if isinstance(df_contribution_mean,
                                                                    pd.DataFrame) else pd.DataFrame(
        df_contribution_mean, dtype=float).T
        df_contribution_mean.index = [y.columns[0]]
        df_contribution_mean.columns = ["Mean " + factor for factor in df_contribution.columns]

        return {
            "Rolling Regression Coefficients": df_rolling_regression,
            "Mean Rolling Regression Coefficients": df_rolling_regression_mean,
            "Factors Contributions": df_contribution,
            "Mean Factors Contributions": df_contribution_mean
        }