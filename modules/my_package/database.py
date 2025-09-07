import os
import pandas as pd
from modules.my_package.exceptions import DataLoadersError

class DataLoaders:
    """
    docstring: Class for retrieving data of the requested fund provided as input,
    along with factor data at the chosen frequency, to compile everything into a single DataFrame organized by date.
    Performs dynamic formatting based on file formats to enable the user to perform factor analysis with any fund.

    Attributes
    ----------
    data_base : pd.DataFrame
        The database formatted for analysis

    Methods
    -------
    extract_data()-> pd.DataFrame:
        Main method that manages the calls to the class methods to format the data.
    compute_final_data() -> pd.DataFrame:
        The method that manages the final modeling of the data frame.
    finds_directory()-> str:
        Allows finding the project file path to access the file containing the data.
    check_file()->str:
        Method that handles the file format.
    extract_factor_data() -> pd.DataFrame:
         Method that will repeat the calls to the extraction for each factor to obtain the final DataFrame.
    extract_bench_data(): -> pd.DataFrame
        Main method that manages the calls to the class methods to format the data.
    open_data() ->pd.DataFrame
        Method that returns the factor DataFrame or the raw fund data DataFrame.
    cleaning_data() -> pd.DataFrame
        Method that manages the dynamic extraction of raw data, cleaning, and merging of data.
    search_start_df() ->tuple
        Method that will manage the calls to the methods that identify the indices of the start of the dates and values.
    search_start_fund_df() -> tuple
         Method that manages the calls to methods for determining the row and column indices based on whether the file is in CSV or Excel format for fund.
    search_start_csv_funds() -> tuple
        Dynamic method for CSV files that will retrieve the row and column indices.
    search_start_excel_funds() -> tuple
        Dynamic method for Excel files that will retrieve the row and column indices.
    search_start_factor_df() -> tuple
       Method for Factor files that will return the correct row and column indices.
    compute_data() -> pd.Dataframe
        Method that will create the properly formatted DataFrame.
    merge_data() -> pd.DataFrame
        Method that will merge the initial DataFrame containing the fund data with the newly cleaned DataFrame
    convert_date()-> pd.to_datetime:
        Converts a date from a string using multiple possible formats.
    """

    def __init__(self, list_funds_name: list, freq: str, fct, bench: str):
        self.data_base: pd.DataFrame = self.extract_data(list_funds_name, freq, fct, bench)

    def extract_data(self, list_funds_name: tuple, freq: str, fct, bench) -> pd.DataFrame:
        """
        Main method that manages the calls to the class methods to format the data.

        Parameters
        ----------
        list_funds_name : tuple
            List of name of the fund requested by the user for analysis.
        freq : str
            Frequency of the analysis requested by the user.
        factor: Untyped
            Contains the list of factors that the user requested to include in the analysis, or is None if the call is not for the factors.
        bench :
            Name of the benchmark chosen by the user.

        Returns
        -------
        pd.DataFrame
            The DataFrame containing the NAVs (Net Asset Values) of the fund along with the factors, organized by date.
        """

        directory = self.finds_directory()
        data = None

        for funds_name in list_funds_name:
            for file in os.listdir(directory):  # Iterate over all the files.
                if funds_name in file:
                    extension = self.check_file(file)
                    data_brut = self.open_data(file, directory, extension, True, None, funds_name)
                    clean_data = self.cleaning_data(data_brut, True, file, None, funds_name)
                    if len(list_funds_name) != 0:
                        data = self.merge_data(data, clean_data, funds_name)
                    else:
                        data = clean_data.copy()
                    break

        if "RF" not in fct:
            fct.append("RF")

        if fct: data = self.extract_factor_data(freq, True, data, directory, fct)
        if bench: data = self.extract_bench_data(directory, data, bench)

        data = self.compute_final_data(data, bench, list_funds_name)

        fct.remove("RF")
        return data

    def compute_final_data(self, data: pd.DataFrame, bench: str, list_funds_name: tuple) -> pd.DataFrame:
        """
            The method that manages the final modeling of the data frame.

            Parameters
            ----------
            data : pd.DataFrame
                The data frame containing all the data.
            bench : str
                Name of the benchmark chosen by the user.
            list_funds_name : tuple
                List of name of the fund requested by the user for analysis.
            Returns
            -------
            pd.DataFrame
                The final data frame used for the analysis.
        """

        data['Date'] = data['Date'].dt.date
        data.set_index(data['Date'], inplace=True)
        data.index = pd.to_datetime(data.index)
        data = data.drop(columns='Date')
        for col in data.columns: data[col] = data[col].astype(str).str.replace(',', '.').astype(float)
        data = data.apply(pd.to_numeric, errors='coerce')

        cols = list(data.columns)
        cols.remove(bench)
        cols.insert(len(list_funds_name), bench)
        data = data[cols]

        data[list_funds_name] = data[list_funds_name].pct_change()
        data[bench] = data[bench].pct_change()
        data = data.iloc[1:]

        return data

    def finds_directory(self) -> str:
        """
        Allows finding the project file path to access the file containing the data.

        Returns
        -------
        str
            Path to the file where the data is stored.

        Raises
        ------
        DataDirectoryNotFound
            If the data directory is not found.
        """

        current_directory = os.path.dirname(os.path.abspath(__file__))
        project_directory = os.path.abspath(os.path.join(current_directory, '..', '..'))  # Go up two levels.
        data_directory = os.path.join(project_directory, 'data')  # Add the 'data' folder to the path.

        if not os.path.exists(data_directory):
            raise DataLoadersError.DataDirectoryNotFound(data_directory)

        return data_directory

    def check_file(self, file: str) -> str:
        """
        Method that handles the file format.

        Parameters
        ----------
        file : str
            The file name.

         Returns
        -------
        str
            The file extension or an error if the extension is not listed in the code.

        Raises
        ------
        UnsupportedExtension
            If the file has an unsupported extension.
        """

        if file.endswith(".xls"):
            return "xlrd"
        elif file.endswith(".xlsx"):
            return "openpyxl"
        elif file.endswith(".csv"):
            return "csv"
        else:
            DataLoadersError.UnsupportedExtension(file)

    def extract_factor_data(self, freq: str, find_funds: bool, data: pd.DataFrame, directory: str,
                            factors) -> pd.DataFrame:

        """
        Method that will repeat the calls to the extraction,
        cleaning, and merging methods for each factor to obtain the final DataFrame
        with the fund values and factor data.

        Parameters
        ----------
        freq : str
            Frequency of the analysis requested by the user.
        find_funds :bool
            Boolean variable confirming that the fund's data has already been processed.
        data :pd.DataFrame
            DataFrame containing the already processed fund data.
        directory : str
            Path containing all the data files.
        factor: Untyped
            Contains the list of factors that the user requested to include in the analysis, or is None if the call is not for the factors.

        Returns
        -------
        pd.DataFrame
            Final DataFrame with the fund values and factors, organized by date.
        """

        for file in os.listdir(directory):
            if "Factor" in file and freq in file and find_funds is True:
                extension = self.check_file(file)
                data_brut = self.open_data(file, directory, extension, False, factors, None)
                data = self.merge_data(data, data_brut, file)
                break  # Works only for one factor file.

        return data

    def extract_bench_data(self, directory: str, data: pd.DataFrame, bench: str) -> pd.DataFrame:
        """
        Main method that manages the calls to the class methods to format the data.

        Parameters
        ----------
        directory : str
            Path containing all the data files.
        data : pd.DataFrame
            Dataframe on which we will add the benchmark data.
        bench :
            Name of the benchmark chosen by the user.

        Returns
        -------
        pd.DataFrame
        The new dataframe containing the benchmark values..
        """

        for file in os.listdir(directory):
            if bench in file:
                extension = self.check_file(file)
                data_brut = self.open_data(file, directory, extension, True, None,
                                           bench)  # appel avec true car meme principe que pour un fonds
                clean_data = self.cleaning_data(data_brut, True, file, None, bench)
                data = self.merge_data(data, clean_data, bench)
                break  # Works only for one benchmark file.

        return data

    def open_data(self, file: str, directory: str, extension: str, is_fund: bool, factors, name: str) -> pd.DataFrame:
        """
        Method that will open the corresponding factor sheet from the folder containing the factors
        and will invoke the cleaning and merging methods to obtain the factor DataFrame by date,
        when the method is called for factor data. If the method is called for the fund data,
        it simply returns the raw DataFrame of the fund file data.

        Parameters
        ----------
        file : str
            The file name.
        directory : str
            Path containing all the data files.
        extension : str
            The file extension
        is_fund : bool
            Boolean variable to determine whether the method is being executed for extracting the fund data or the factor data.
        factor : tuple
            Contains the list of factors that the user requested to include in the analysis, or is None if the call is not for the factors.

        Returns
        -------
        pd.DataFrame
             The factor DataFrame by date, or simply the raw DataFrame of the fund data.

        Raises
        ------
        FileOpenError
            If the file cannot be opened.
        """

        directory = os.path.join(directory, file)  # Creation of the file path with the folder name.
        if is_fund:
            if extension == "csv":
                try:
                    df = pd.read_csv(directory)
                    return df
                except Exception:
                    raise DataLoadersError.FileOpenError(directory, extension)
            else:
                try:
                    df = pd.read_excel(directory, engine=extension)
                    return df
                except Exception:
                    raise DataLoadersError.FileOpenError(directory, extension)
        else:
            data = None
            if isinstance(factors,
                          str):  # Checks if factor is a string, otherwise, it is a tuple containing multiple factors.
                try:
                    excel_data = pd.read_excel(directory, sheet_name=factors, engine=extension)
                except Exception:
                    raise DataLoadersError.FileOpenError(directory, extension)

                clean_data = self.cleaning_data(excel_data, False, file, factors,
                                                factors)  # Data formatting for the factors.
                data = self.merge_data(data, clean_data, factors)

            else:  # factros is a tuple containing multiple factors.
                for factor in factors:  # Data formatting for all factors.
                    try:
                        excel_data = pd.read_excel(directory, sheet_name=factor, engine=extension)
                    except Exception:
                        raise DataLoadersError.FileOpenError(directory, extension)

                    clean_data = self.cleaning_data(excel_data, False, file, factor, factor)
                    data = self.merge_data(data, clean_data, factor)

            return data

    def cleaning_data(self, data: pd.DataFrame, is_fund: bool, file: str, factor, name: str) -> pd.DataFrame:
        """
        Method that manages the dynamic extraction of raw data, cleaning, and merging of data.

        Parameters
        ----------
        data : pd.DataFrame
            Raw DataFrame from the file where we aim to extract and clean the data.
        is_fund : bool
            Boolean variable to determine whether the method is being executed for extracting the fund data or the factor data.
        file : str
            The file name.
        factor : str
            Contains the list of factors that the user requested to include in the analysis, or is None if the call is not for the factors.
        Returns
        -------
        pd.DataFrame
            The cleaned DataFrame with the dates and values from the file.
        """

        date_row, date_col, data_row, data_col = self.search_start_df(data, is_fund, factor)
        if data_row is not None:
            clean_df = self.compute_data(data, date_row, date_col, data_row, data_col, file, name)
            return clean_df

        else:
            print(
                "An error occurred in data detection. Please check that the files contain dates and corresponding values.")

    def search_start_df(self, data: pd.DataFrame, is_fund: bool, factor: str) -> tuple:
        """
        Method that will manage the calls to the methods that identify the indices of the start of the dates and values
        to be extracted from the raw DataFrame, depending on whether it is for the fund or for the factors.

        Parameters
         ----------
        data : pd.DataFrame
            Raw DataFrame from the file where we aim to extract and clean the data.
        is_fund : bool
            Boolean variable to determine whether the method is being executed for extracting the fund data or the factor data.
        factor : str
            The factor for which the data is being extracted, if the method is called for a factor.
        Returns
        -------
        tuple
            The list of row and column indices in the raw DataFrame where the dates and data to be extracted begin.
        """

        if is_fund:
            date_row, date_col, data_row, data_col = self.search_start_fund_df(data)
        else:
            date_row, date_col, data_row, data_col = self.search_start_factor_df(data, factor)

        return date_row, date_col, data_row, data_col

    def search_start_fund_df(self, data: pd.DataFrame) -> tuple:

        """
        Method that manages the calls to methods for determining the row and column indices
        based on whether the file is in CSV or Excel format for fund.

        Parameters
        ----------
        data : pd.DataFrame
            Raw DataFrame from the file where we aim to extract and clean the data.

        Returns
        -------
        tuple
            The list of row and column indices in the raw DataFrame where the dates and data to be extracted begin.

        Raises
        ------
        SearchStartDateFactorError
            If the starting indices of the DataFrame are not found using the dynamic method.

        """

        if any("date" in col.lower() for col in
               data.columns):  # CSV file handling for the date: we check if the word "date" appears in any of the column headers.
            date_row, date_col, data_row, data_col = self.search_start_csv_funds(data)
        else:  # Otherwise, we iterate over the first 30 rows of each column to find the word "date".
            date_row, date_col, data_row, data_col = self.search_start_excel_funds(data)
            if date_row is None or date_col is None or data_row is None or data_col is None:
                raise DataLoadersError.SearchStartDateFactorError()  # if the starting indices of the DataFrame are not found

        return date_row, date_col, data_row, data_col

    def search_start_csv_funds(self, data: pd.DataFrame) -> tuple:

        """
        Dynamic method for CSV files that will retrieve the row and column indices where the dates start,
        based on the column where the word "date" appears, and the values based on whether the following
        column contains float values, or if the next column is labeled "VL" or "Cloture".

        Parameters
        ----------
        data : pd.DataFrame
            Raw DataFrame from the file where we aim to extract and clean the data.

        Returns
        -------
        tuple
            The list of row and column indices in the raw DataFrame where the dates and data to be extracted begin.

        Raises
        ------
        SearchStartDateFundError
            If the starting indices of the DataFrame are not found using the dynamic method.
        """

        data_row = None
        data_col = None
        try:
            date_row, date_col = 0, (data.columns.str.lower().str.contains(
                'date')).argmax()  # If the word is found, we then retrieve the indices.
        except Exception:
            raise DataLoadersError.SearchStartDateFundError()
        count = 0
        for j in range(date_col,
                       len(data.columns)):  # If the date is found, we then search for the values corresponding to the dates.
            if ((isinstance(data.iloc[date_row, j], float) and not pd.isna(data.iloc[date_row, j]))
                    or (isinstance(data.iloc[date_row, j], int)) or (
                            data.columns[j] == "VL" or data.columns[j] == "Cloture")):
                data_row, data_col = date_row, j
                break
            elif count > 10:  # Condition to stop the iteration if too many columns have already been checked.
                break
            count += 1  # Incrementing the variable to determine if we should stop.

        if data_row is None or data_col is None:
            raise DataLoadersError.SearchStartDateFundError()  # if the starting indices of the DataFrame are not found

        return date_row, date_col, data_row, data_col

    def search_start_excel_funds(self, data) -> tuple:
        """
        Dynamic method for Excel files that will retrieve the row and column indices where the dates start,
        based on the column where the word "date" appears, and the values based on whether the following
        column contains float values.

        Parameters
        ----------
        data : pd.DataFrame
            Raw DataFrame from the file where we aim to extract and clean the data.

        Returns
        -------
        tuple
            The list of row and column indices in the raw DataFrame where the dates and data to be extracted begin.

        Raises
        ------
        SearchStartDateFundError
            If the starting indices of the DataFrame are not found using the dynamic method.

        """
        # By default
        date_row = None
        date_col = None
        data_row = None
        data_col = None
        date_find = False

        for j in range(0, len(data.columns)):  # Iteration over each column.
            count = 0
            for i in range(0, len(data)):  # Iteration over each row.
                if isinstance(data.iloc[i, j], str) and "date" == data.iloc[
                    i, j].strip().lower():  # Check if the word "date" is present in the box.
                    date_row, date_col = i + 1, j
                    date_find = True
                    continue

                elif count > 50:
                    break  # Condition to switch columns if too many rows have already been checked.

                count += 1  # Incrementing the variable to determine if we move to the next column.

                if date_find is True:  # If the indices of the dates have been found, take the first float values corresponding to the dates.
                    # if isinstance(data.iloc[date_row, j], float) and not pd.isna(data.iloc[date_row, j]):
                    # data_row, data_col = date_row, j
                    # break

                    if pd.to_numeric(data.iloc[date_row, j], errors='coerce') == data.iloc[date_row, j] or isinstance(
                            data.iloc[date_row, j], (int, float)):
                        data_row, data_col = date_row, j
                        break

        if date_row is None or date_col is None or data_row is None or data_col is None:
            raise DataLoadersError.SearchStartDateFundError()  # if the starting indices of the DataFrame are not found

        return date_row, date_col, data_row, data_col

    def search_start_factor_df(self, data: pd.DataFrame, factor: str) -> tuple:

        """
        Method to dynamically find the indices of dates in the file containing the factor data,
        then retrieve values using fixed indices by default (not dynamic for the factors).

        Parameters
        ----------
        data : pd.DataFrame
            Raw DataFrame from the file where we aim to extract and clean the data.
        factor : str
            The factor for which the data is being extracted.

        Returns
        -------
        tuple
            The list of row and column indices in the raw DataFrame where the dates and data to be extracted begin.

        """
        for j in range(0, len(data.columns)):  # Iteration over each column.
            count = 0
            for i in range(0, len(data)):  # Iteration over each row
                if isinstance(data.iloc[i, j], str) and "date" in data.iloc[
                    i, j].lower().split():  # Check if the word "date" is present in the cell
                    date_row, date_col = i + 1, j
                    if factor == "RF":
                        data_row, data_col = date_row, 1  # Fixed for the factors
                        return date_row, date_col, data_row, data_col
                    else:
                        data_row, data_col = date_row, 24  # Fixed for the factors
                        return date_row, date_col, data_row, data_col
                elif count > 50:
                    break  # Condition to switch columns if too many rows have already been checked

                count += 1  # If the indices of the dates have been found, take the first float values corresponding to the dates.

    def compute_data(self, data: pd.DataFrame, date_row: int, date_col: int, data_row: int, data_col: int, file: str,
                     name: str) -> pd.DataFrame:
        """
        Method that will create the properly formatted DataFrame with dates in the first column and values in the second.

        Parameters
        ----------
        data : pd.DataFrame
            Raw DataFrame from the file where we aim to extract and clean the data.
        date_row : int
            The index of the row where the dates are in the raw DataFrame.
        date_col : int
            The index of the column where the dates are in the raw DataFrame.
        data_row : int
            The index of the row where the data are in the raw DataFrame.
        data_col : int
            The index of the column where the data are in the raw DataFrame.


        Returns
        -------
        pd.DataFrame
            The formatted DataFrame

        Raises
        ------
        ExtractError
            Exception raised if the data extraction has failed.

        """

        try:
            dates = data.iloc[date_row:, date_col]
            dates = self.convert_date(dates, file)
            values = data.iloc[data_row:, data_col]
        except Exception:
            raise DataLoadersError.ExtractError(date_row, date_col, data_row, data_col, file)
        return pd.DataFrame({'Date': dates.values, name: values.values})

    def merge_data(self, data: pd.DataFrame, clean_data: pd.DataFrame, factor: str) -> pd.DataFrame:
        """
        Method that will merge the initial DataFrame containing the fund data
        with the newly cleaned DataFrame that will progressively contain the factors.

        Parameters
        ----------
        data : pd.DataFrame
            The initial DataFrame to which the new formatted values will be added.
        clean_data : pd.DataFrame
            The formatted data DataFrame that will be added to the initial DataFrame.
        factor : str
            The factor for which the data is being extracted, if the method is called for a factor.

        Returns
        -------
        pd.DataFrame
            The final DataFrame with the merged data.

        Raises
        ------
        MergeDfError
            Exception raised if the data merge has failed.

        """

        if clean_data.empty:
            pass
        elif data is None:
            data = clean_data.copy()
            data.rename(columns={data.columns[1]: factor}, inplace=True)
        else:
            try:
                data['Date'] = pd.to_datetime(data['Date'])
                clean_data['Date'] = pd.to_datetime(clean_data['Date'])
                data = pd.merge(data, clean_data, on='Date', how='outer', suffixes=('', factor))
            except Exception:
                raise DataLoadersError.MergeDfError(factor)

            data = data.sort_values(by='Date').reset_index(drop=True)
            data = data.dropna()
        return data

    def convert_date(self, date: str, filepath: str) -> pd.to_datetime:
        """
         Converts a date from a string using multiple possible formats.
         If the date format is not recognized, it raises an exception with additional details.

        Parameters:
        ----------
        date : str
            The string representing the date to convert.
        filepath : str
            The path of the file containing the date.

        Returns:
        ----------
        pd.Timestamp:
            The converted date.

        Raises
        ------
        ConvertDateError
            Exception raised if unable to convert dates in the file.
        """

        date_formats = [
            '%m/%d/%Y',
            '%d.%m.%Y',
            '%Y-%m-%d',
            '%d/%m/%Y',
        ]
        for fmt in date_formats:
            try:
                return pd.to_datetime(date, format=fmt)
            except ValueError:
                continue

        try:
            return pd.to_datetime(date)
        except Exception:
            raise DataLoadersError.ConvertDateError(filepath, date_formats)