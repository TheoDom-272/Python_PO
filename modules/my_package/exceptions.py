class FinancialAssetError(ValueError):
    """Base class for all exceptions related to financial asset calculations.""" 
    pass


# Définir chaque exception normalement
class InvalidPriceError(FinancialAssetError):
    """
    Exception raised when the price is zero or negative.
    """
    def __init__(self, price=None, message="Price cannot be zero or negative."):
        self.price = price
        super().__init__(message)


class InvalidMethodError(FinancialAssetError):
    """
    Exception raised for invalid return calculation method.
    """
    def __init__(self, method=None):
        message = f"Invalid method '{method}'. Use 'simple' or 'log'."
        super().__init__(message)


class MissingPriceColumnError(FinancialAssetError):
    """
    Exception raised when the 'price' column is missing in the DataFrame.
    """
    def __init__(self):
        super().__init__("DataFrame must contain a 'price' column.")

class IncorrectInputType(FinancialAssetError):
    """
    Exception raised when the type or dtype of an input is incorrect.
    """
    def __init__(self, input_type=None, input_dtype=None, required_type=None, required_dtype=None, d_type=False):
        self.input_type = input_type
        self.input_dtype = input_dtype
        self.required_type=required_type
        self.required_dtype = required_dtype
        self.d_type = d_type
        if not d_type:
            super().__init__(f"The type of the input: '{input_type}' is incorrect. Must be of type: '{required_type}'")
        else:
            super().__init__(f"The dtype of the input: '{input_dtype}' is incorrect. Must be of dtype: '{required_dtype}'")
            
class NotEnoughData(FinancialAssetError):
    """
    Exception raised when there is not enough data point provided.
    """
    def __init__(self, required_nb_data_point=None):
        self.required_nb_data_point = required_nb_data_point
        super().__init__(f"Not enough data point(s) provided. Minimum number of data point(s) required: {required_nb_data_point}")


class FundError(Exception):
    """Base class for fund management-related exceptions."""
    pass

    class FundAlreadyExists(Exception):
        """Raised when a fund is added twice to a composite fund."""
        def __init__(self, fund_name):
            super().__init__(f"Fund '{fund_name}' is already in the collection.")


    class FundNotFound(Exception):
        """Raised when attempting to remove a fund that does not exist."""
        def __init__(self, fund_name):
            super().__init__(f"Fund '{fund_name}' is not in the collection.")


    class MetricComputation(Exception):
        """Raised when a metric computation fails."""
        def __init__(self, metric_name, fund_name, details=""):
            super().__init__(f"Error computing metric '{metric_name}' for fund '{fund_name}': {details}")


class DataLoadersError(ValueError):
    """Base class for all exceptions related to DataLoaders class."""

    class DataDirectoryNotFound(ValueError):
        """
        Exception raised when the data directory is not found.
        """
        def __init__(self, data_directory):
            message = f"The 'data' directory is not found: {data_directory}"
            super().__init__(message)


    class UnsupportedExtension(ValueError):
        """
        Exception raised when the file has an unsupported extension for the data_base
        """

        def __init__(self, file):
            message = f"Warning: the file '{file}' has an unsupported extension for the data_base. Supported extensions are: .xls, .xlsx, .csv."
            super().__init__(message)


    class FileOpenError(ValueError):
        """
        Exception raised when a file cannot be opened.
        """

        def __init__(self, directory, extension):
            message = f"Failed to open the file '{directory}' with extension '{extension}'."
            super().__init__(message)

    class SearchStartDateFundError(ValueError):
        """
        Exception raised if the starting indices of the DataFrame are not found using the dynamic method for fund.
        """
        def __init__(self):
            message = ("The start of the date values and the values were not found in the file. "
                       "Please ensure the date column is labeled with the word 'date' and that the values are properly aligned with the corresponding dates.")
            super().__init__(message)

    class SearchStartDateFactorError(ValueError):
        """
        Exception raised if the starting indices of the DataFrame are not found using the dynamic method for Factor.
        """
        def __init__(self):
            message = ("The start of the date values and the data values were not found in the file. "
                       "Please ensure that in the file containing the factors, the factor values for each sheet "
                       "are correctly aligned with the dates, in column 1 for the 'RF' factor and in column 24 for the others.")
            super().__init__(message)

    class ExtractError(ValueError):
        """
        Exception raised if the data extraction has failed.
        """
        def __init__(self,date_row,date_col,data_row,data_col,file):
            message = (f"The data extraction in the file {file}, with the date row-column indices {date_row}, {date_col}, "
                       f"and the value row-column indices {data_row}, {data_col}, has failed.")
            super().__init__(message)

    class MergeDfError(ValueError):
        """
        Exception raised if the data merge has failed.
        """
        def __init__(self,factor):
            message = f"The data merge with the factor '{factor}' has failed."
            super().__init__(message)

    class ConvertDateError(ValueError):
        """
        Exception raised if unable to convert dates in the file.
        """
        def __init__(self,filepath,date_format):
            message = (f"Unable to convert dates in the file '{filepath}'. "
                       f""f"The supported formats are: {', '.join(date_format)}")
            super().__init__(message)

class DashBoardError(ValueError):
    """
    Base class for all exceptions related to DashBoard class.
    """

    class DirectoryNotExist(ValueError):
        """
        Throw an exception if the path to the data is not found to add the user's data.
        """

        def _init_(self, upload_folder):
            message = (f"The directory {upload_folder} does not exist !")
            super()._init_(message)

    class EmptyList(ValueError):
        """
        Exception raised if no fund or benchmark files matching the criteria are found.
        """
        def __init__(self, data_folder):
            message = (f"No funds or benchmarks found in the file path {data_folder}. "
                       f"Please ensure that fund names do not contain the words 'Factors' or 'Bench'"
                       f" and that benchmark file names include the word 'Bench' to allow for selection.")
            super().__init__(message)

    class AttributeError(ValueError):
        """
        Exception raised if the attribute is empty.
        """
        def __init__(self, attribute):
            message = f"The attribute {attribute} failed to be properly implemented on the Streamlit interface."
            super().__init__(message)

    class SelectedError(ValueError):
        """
        Exception raised if no fund or other attribute has been selected by the user.
        """

        def __init__(self,attribute):
            message = f"No {attribute} has been selected. Please choose a {attribute}."
            super().__init__(message)

    class GraphMismatchError(ValueError):
        """
        Exception raised if the columns we want to display in the graph are not found in the provided dataframe.
        """

        def __init__(self,x,df):
            message = f"Column '{x}' not found in the DataFrame {df.columns}."
            super().__init__(message)

    class ContainerError(ValueError):
        """
        Exception raised if the requested container to place the graph on the interface is not among those managed by the method.
        """
        def __init__(self, container):
            message = f"Invalid container. Choose 'main', 'sidebar', or 'expander', not {container}"
            super().__init__(message)

    class StreamliteTableDataError(ValueError):
        """
        Exception raised if the requested container to place the graph on the interface is not among those managed by the method.
        """
        def __init__(self, data):
            message = (f"The dataframe formatted for display on Streamlit is empty. "
                       f"Please verify that the data passed as an argument to the function is not empty. "
                       f"Here is the data provided as a parameter : {data}")
            super().__init__(message)

    class StreamliteTableLabelsError(ValueError):
        """
        Exception raised if the number of row or column labels we wish to display with the data
        does not match the size of the data provided as a parameter.
        """
        def __init__(self, n,n_label,params):
            message = (f"The number of {params} labels passed for the requested data display does not match. "
                       f"There are {n} rows for {n_label} labels.")
            super().__init__(message)

    class FinalDataBaseError(ValueError):
        """
        Exception raised if there are no data construction errors in the DataLoader class,
        but the output dataframe retrieved by the Dashboard class is empty.
        """
        def __init__(self):
            message = "The dataframe created with the DataLoader class was not successfully transmitted to the Dashboard class."
            super().__init__(message)

    class MismatchList(ValueError):
        """
        Exception raised if there are no data construction errors in the DataLoader class,
        but the output dataframe retrieved by the Dashboard class is empty.
        """
        def __init__(self,n_list_tbl,n_list_title):
            message = (f"The number of tables ({n_list_tbl}) to be displayed does not match the number of table titles ({n_list_title}) passed as parameters to the method."
                       f" Please ensure the sizes match.")
            super().__init__(message)

    class MaxTableShapeError(ValueError):
        """
        Exception raised if a table we wish to display exceeds the maximum number of columns (12).
        """

        def __init__(self, name_table, col_count):
            message = (f"The table {name_table} exceeds the maximum allowed column size for display (12 columns max). "
                       f"The number of columns in the dataframe is {col_count}.")
            super().__init__(message)

    class LaunchStreamliteError(ValueError):
        """
        Error raised if the file containing the Streamlit class is not found...
        """

        def __init__(self, streamlit_script_path):
            message = f"The file {streamlit_script_path} does not exist."
            super().__init__(message)


# Exceptions assignation as FinancialAssetError attributs
FinancialAssetError.InvalidPriceError = InvalidPriceError
FinancialAssetError.InvalidMethodError = InvalidMethodError
FinancialAssetError.MissingPriceColumnError = MissingPriceColumnError
FinancialAssetError.IncorrectInputType = IncorrectInputType
FinancialAssetError.NotEnoughData = NotEnoughData