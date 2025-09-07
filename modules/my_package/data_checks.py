import pandas as pd
import functools
from typing import get_type_hints, Optional
from modules.my_package.exceptions import FinancialAssetError


class DataChecks:
    """
    A class containing methods for performing validation checks on dataframes used in financial analysis.

    The purpose of this class is to ensure that the 'x' and 'y' dataframes passed to it are correctly formatted
    for further analysis. The checks include validating column structure, data types, row counts, and index consistency.
    """

    def init(self):
        pass

    @staticmethod
    def validate_types(func):
        """
        A decorator to automatically validate the argument types
        based on the function's type annotations.

        If an argument's type does not match the expected type, a custom
        FinancialAssetError.IncorrectInputType is raised.
        """

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Retrieve type annotations from the function
            hints = get_type_hints(func)

            # Retrieve the passed arguments
            arg_names = func.__code__.co_varnames[:func.__code__.co_argcount]

            # Combine args and kwargs into a single dictionary
            all_args = dict(zip(arg_names, args))
            all_args.update(kwargs)

            # Validate types
            for arg_name, arg_value in all_args.items():
                expected_type = hints.get(arg_name)
                if expected_type:
                    # Check if the argument matches the expected type
                    if not isinstance(arg_value, expected_type):
                        raise FinancialAssetError.IncorrectInputType(
                            f"Argument '{arg_name}' must be of type {expected_type}, "
                            f"but received {type(arg_value).__name__}."
                        )

            # Call the original function
            return func(*args, **kwargs)

        return wrapper

    @staticmethod
    def check_unique_dataframe(x: pd.DataFrame) -> None:
        """
        Validates the structure and content of the 'x' DataFrame.

        This method checks that the 'y' DataFrame has 1 column with datetime as index named 'date' and the column
        containing float values. Additionally, it validates the 'x' DataFrame
        to ensure it has at least one column, two rows, and that all columns contain numeric values. The method also checks that
        both DataFrames have the same number of rows.

        Parameters:
        x (pd.DataFrame): The 'x' DataFrame to validate, containing numerical data.
        y (optional) (pd.DataFrame): The 'y' DataFrame to validate, with 'date' as index and numerical values in the first column.

        Raises:
        AssertionError: If 'y' does not meet the specified structural or data type requirements.
        ValueError: If 'x' does not meet the specified structural or data type requirements or if the number of rows in 'x' and 'y' are mismatched.
        """
        # Data validation checks for 'x' DataFrame
        # Check if x has at least one column
        if x.shape[1] < 1 or x.empty:
            raise ValueError("DataFrame 'x' must have at least one column.")
        # Check if x has at least two rows
        if x.shape[0] < 2:
            raise ValueError("DataFrame 'x' must have at least two rows.")
        # Check if all columns in x are numeric
        if not all(pd.api.types.is_numeric_dtype(x[col]) for col in x.columns):
            raise ValueError("All columns in 'x' must be numeric.")

        return

    @staticmethod
    def check_dataframe(x: pd.DataFrame, y: Optional[pd.DataFrame]) -> None:
        """
        Validates the structure and content of the 'x' and 'y' DataFrames.

        This method checks that the 'y' DataFrame has 1 column with datetime as index named 'date' and the column
        containing float values. Additionally, it validates the 'x' DataFrame
        to ensure it has at least one column, two rows, and that all columns contain numeric values. The method also checks that
        both DataFrames have the same number of rows.

        Parameters:
        x (pd.DataFrame): The 'x' DataFrame to validate, containing numerical data.
        y (optional) (pd.DataFrame): The 'y' DataFrame to validate, with 'date' as index and numerical values in the first column.

        Raises:
        AssertionError: If 'y' does not meet the specified structural or data type requirements.
        ValueError: If 'x' does not meet the specified structural or data type requirements or if the number of rows in 'x' and 'y' are mismatched.
        """
        # Data validation checks for 'x' DataFrame
        # Check if x has at least one column
        if x.shape[1] < 1:
            raise ValueError("DataFrame 'x' must have at least one column.")
        # Check if x has at least two rows
        if x.shape[0] < 2:
            raise ValueError("DataFrame 'x' must have at least two rows.")
        # Check if all columns in x are numeric
        if not all(pd.api.types.is_numeric_dtype(x[col]) for col in x.columns):
            raise ValueError("All columns in 'x' must be numeric.")

        if y is not None:
            # Data validation checks for 'y' DataFrame
            if y.shape[1] != 1:
                raise AssertionError("The 'y' DataFrame must have 1 column.")
            # Check if y has at least two rows
            if y.shape[0] < 2:
                raise ValueError("DataFrame 'x' must have at least two rows.")
            # Check type of y index
            if not pd.api.types.is_datetime64_any_dtype(y.index):
                raise AssertionError("The index must be of datetime type.")
            # Check name of y index
            if y.index.name.lower() != 'date':
                raise AssertionError("The name of the index must be 'date'.")
            # Check type (dtype) of y values
            if not pd.api.types.is_float_dtype(y.iloc[:, 0]):
                raise AssertionError("The first column must be of float type.")
            # Check if x and y have the same number of rows
            if x.shape[0] != y.shape[0]:
                raise ValueError("DataFrame 'x' and 'y' must have the same number of rows.")

        return
