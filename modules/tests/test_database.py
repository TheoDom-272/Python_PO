import unittest
import numpy as np
import pandas as pd

from modules.my_package.database import DataLoaders

class BaseTestSetup(unittest.TestCase):

    """ Class that sets up the DataFrames used for testing. """

    def setUp(self):
        # Test DataFrame for methods of extracting data from Excel files.
        self.excel_data = pd.DataFrame({
            'Col1': [np.nan, 'date', '2023-01-01', '2023-02-01', '2023-03-01'],
            'Col2': [np.nan, np.nan, 100.1, 200.25, 300.6],
            'Col3': [np.nan, np.nan, 'test1', 'test2', 'test3'],
            'Col4': [np.nan, np.nan, np.nan, 1.5, 3.2]
        })

        # Test DataFrame for methods of extracting data from CSV files.
        self.csv_data = pd.DataFrame({
            'test2': [1.5, 3.2, 4.8],
            'date': ['2023-01-01', '2023-02-01', '2023-03-01'],
            'vl': [100.1, 200.25, 300.5],
            'test1': ['test1', 'test2', 'test3'],
        })

        #Class initialization to call the methods.
        self.test_loaders = DataLoaders(["JPMorgan Funds - America Equity Fund"], "Monthly",["MKT"],"S&P 500 tracker")


class IndexMethod(BaseTestSetup):
    """

    Class that inherits from the class containing the test DataFrames
    and will test the methods of the Database class that extracts the indices, dates, and values from raw DataFrames.

    """

    def test_excel_date_row(self):
        date_row, _, _, _ = self.test_loaders.search_start_excel_funds(self.excel_data)
        self.assertAlmostEqual(date_row, 2, delta=0)

    def test_excel_date_col(self):
        _, date_col, _, _ = self.test_loaders.search_start_excel_funds(self.excel_data)
        self.assertAlmostEqual(date_col, 0, delta=0)

    def test_excel_data_row(self):
        _, _, data_row, _ = self.test_loaders.search_start_excel_funds(self.excel_data)
        self.assertAlmostEqual(data_row, 2, delta=0)

    def test_excel_data_col(self):
        _, _, _, data_col = self.test_loaders.search_start_excel_funds(self.excel_data)
        self.assertAlmostEqual(data_col, 3, delta=0)

    def test_csv_date_row(self):
        date_row, _, _, _ = self.test_loaders.search_start_csv_funds(self.csv_data)
        self.assertAlmostEqual(date_row, 0, delta=0)

    def test_csv_date_col(self):
        _, date_col, _, _ = self.test_loaders.search_start_csv_funds(self.csv_data)
        self.assertAlmostEqual(date_col, 1, delta=0)

    def test_csv_row(self):
        _, _, data_row, _ = self.test_loaders.search_start_csv_funds(self.csv_data)
        self.assertAlmostEqual(data_row, 0, delta=0)

    def test_csv_col(self):
        _, _, _, data_col = self.test_loaders.search_start_csv_funds(self.csv_data)
        self.assertAlmostEqual(data_col, 2, delta=0)



class DataframeMethod(BaseTestSetup):
    """
    Class that inherits from the class containing the test DataFrames
    and overrides the setup method to obtain new test DataFrames,
    in order to test the methods of the Database class that extract and merge data.
    """

    def setUp(self):
        super().setUp() # Overriding the setUp method of the parent class.
        self.expected_result = pd.DataFrame({
            'Date': pd.to_datetime(['2023-01-01', '2023-02-01', '2023-03-01']),
            'Value': [100.1, 200.25, 300.6],
        })

        self.factor_data = pd.DataFrame({
            "Date": pd.to_datetime(['2023-01-01', '2023-02-01', '2023-03-01']),
            "MKT" : [0.25,0.8,0.66]
        })

        self.expected_result_merge_method = pd.DataFrame({
            'Date': pd.to_datetime(['2023-01-01', '2023-02-01', '2023-03-01']),
            'Value': [100.1, 200.25, 300.6],
            "MKT": [0.25, 0.8, 0.66]
        })

    def test_compute_data(self):
        date_row, date_col, data_row, data_col = 2 ,0 ,2, 1
        result = self.test_loaders.compute_data(self.excel_data, date_row, date_col, data_row, data_col,"test","Value")
        pd.testing.assert_frame_equal(result, self.expected_result) #test de dataframe

    def test_merge_data(self):
        result = self.test_loaders.merge_data(self.expected_result,self.factor_data,"MKT")
        pd.testing.assert_frame_equal(result, self.expected_result_merge_method)  # test de dataframe


