import unittest
from unittest.mock import patch # To create mock objects
import pandas as pd

from modules.my_package.dashboard import Dashboard
from modules.my_package.exceptions import DashBoardError

class DashBoardTest(unittest.TestCase):

    """ Class that sets up the DataFrames used for testing. """

    def setUp(self):
        self.sample_files = ["tracker_test1", "Factors_test2", "Funds_test3"]
        self.dashboard = Dashboard()
        self.data_test = [
            [1, 2, 3],
            [4, 5, 6],
            [7, 8, 9]
        ]

        self.row_labels = ['Row1', 'Row2', 'Row3']
        self.col_labels = ['Col1', 'Col2', 'Col3']

        self.expected_df = pd.DataFrame(self.data_test, columns=self.col_labels, index=self.row_labels)

    @patch('os.listdir') # Allows simulating the os.listdir function in the method for unit testing
    def test_get_fund_or_bench_name_from_folder_for_fund(self, mock_listdir):

        mock_listdir.return_value = self.sample_files
        result = self.dashboard.get_fund_or_bench_name_from_folder(for_fund=True)
        self.assertEqual(result, ["Funds_test3"])

    @patch('os.listdir') # Allows simulating the os.listdir function in the method for unit testing
    def test_get_fund_or_bench_name_from_folder_for_bench(self, mock_listdir):

        mock_listdir.return_value = self.sample_files
        result = self.dashboard.get_fund_or_bench_name_from_folder(for_fund=False)
        self.assertEqual(result, ["tracker_test1"])

    @patch('os.listdir') # Allows simulating the os.listdir function in the method for unit testing
    def test_get_fund_or_bench_name_from_folder_empty_list(self, mock_listdir):

        mock_listdir.return_value = []
        with self.assertRaises(DashBoardError.EmptyList):
            self.dashboard.get_fund_or_bench_name_from_folder(for_fund=True)


    def test_compute_streamlit_table(self):

        result = self.dashboard.compute_streamlit_table(self.data_test, row_labels=self.row_labels, col_labels=self.col_labels)
        pd.testing.assert_frame_equal(result, self.expected_df)


    def test_compute_streamlit_table_with_dataframe_input(self):

        input_df = pd.DataFrame(self.data_test)
        result = self.dashboard.compute_streamlit_table(input_df, row_labels=self.row_labels, col_labels=self.col_labels)
        pd.testing.assert_frame_equal(result, self.expected_df)
