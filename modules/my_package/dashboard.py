
import os
import pandas as pd
import streamlit as st

from modules.my_package.investment_entities import CompositeFund
from modules.my_package.analysis import DescriptiveStats, FactorAnalysis
import inspect

st.set_page_config(layout="wide") # To extend the format of the Streamlit interface
from modules.my_package.database import DataLoaders
from modules.my_package.exceptions import DashBoardError

from PIL import Image
import datetime


class Dashboard(DataLoaders):
    """
    docstring: Class that manages the user interface using the "streamlit" package.
    It allows the user to select the datasets to analyze as well as the factors they wish to use for the analysis,
    and then displays the analysis results.

    Attributes
    ----------
    funds : tuple
        The list of funds that the user can select (use the get_fund_or_bench_name_from_folder method to create the list).
    benchmark: tuple
        The list of benchmark that the user can select (use the get_fund_or_bench_name_from_folder method to create the list).
    factors: tuple
        List of factors available for user selection.
    frequencies: tuple
        List of frequencies that the user can choose from.
    upload_folder : str
        Name of the file storing the data
    selected_fund: str
        Name of the fund selected by the user.
    selected_factors: tuple
        Names of the factors selected by the user.
    selected_frequency: str
        Frequency chosen by the user.
    selected_benchmark: str
        Benchmark chosen by the user.
    selected_riskfree: str
        Name of the dataframe containing the risk-free values.

    Methods
    -------
    upload_file -> None
         Method that allows the user to import their fund's data file to add it to the file containing the project's data
    metrics(self) -> list:
         Property method that returns a list of metrics available in the DescriptiveStats and FactorAnalysis classes.
    get_fund_or_bench_name_from_folder() -> tuple
         Method that retrieves all files in the data folder to create the list of available funds or benchmarks
    select_input_data() -> None
        Propose the choices in the sidebar of the Streamlit interface.
    load_data() -> pd.DataFrame
        Method that loads the data based on the user's choices
    compute_streamlit_graph() ->  None
         Method for creating and displaying graphs on the Streamlit interface.
    compute_streamlit_table() -> None
        Method for creating and displaying graphs on the Streamlit interface.
    display_data() ->pd.DataFrame
        Method that manages the call to data creation methods and returns the final DataFrame.
    display_streamlit_table() -> None
        Displays a list of Streamlit tables with layout management
    setup_page() -> None
         Configure the Streamlit page with a centered title and customizable background and border colors.
    display_row() -> None
        Method for displaying tables row by row to have the tables side by side.
    compute_footer() ->
        Method that models the footer of the Streamlit display.
    run() -> None
        Main method that manages the calls to methods when the user decides to initiate the analysis by pressing the button.
    """

    def __init__(self):

        self.funds = self.get_fund_or_bench_name_from_folder(True) # Create the list of funds available for user selection.
        self.benchmark = self.get_fund_or_bench_name_from_folder(False) # Create the list of benchmarks available for user selection.
        self.factors = ["MKT", "SMB", "HML FF", "HML Devil", "UMD"] # Fixed list of factors available for user selection.
        self.frequencies =["Daily","Monthly"] # List of frequency options.
        self.upload_folder = 'data' #Name of the file storing the data

        # Attributes that will depend on the user's choices.
        self.selected_fund= []
        self.selected_factors = []
        self.selected_metrics = []
        self.selected_frequency = ""
        self.selected_benchmark = ""
        self.selected_riskfree = "RF" # selected by default

    def upload_file(self):
        """
        Method that allows the user to import their fund's data file to add it to the file containing the project's data,
        making the analysis possible with this fund.

        Returns
        ----------
        None :
            Add the file to the file containing the data, and add the fund's name to the user's selection..
        """

        st.header("Remark: for your own data analysis, please download your file that contains the values of your fund")
        st.markdown("Warning, the analysis will only work on your fund if the file contains the word 'Date' with the dates below,"
                    " and next to the dates, numerical values corresponding to the NAVs, all on the first page. Additionally, "
                    "if you wish to import a benchmark, the same rules apply, with one extra condition: the word 'tracker' must appear in the name of the imported file.")

        uploaded_file = st.file_uploader("Choose a file", type=["csv", "xlsx","xls" "txt"])

        if uploaded_file is not None:
            if not os.path.exists(self.upload_folder):
                raise DashBoardError.DirectoryNotExist(self.upload_folder)

            file_path = os.path.join(self.upload_folder, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())


            if 'tracker' in uploaded_file.name:
                self.benchmark =self.get_fund_or_bench_name_from_folder(False)
            else:
                self.selected_fund = self.get_fund_or_bench_name_from_folder(True)

            st.success(f"The file has been successfully uploaded! It is saved as : {file_path}")

        st.markdown("<hr style='border: 1px solid black; margin-top: 30px;'>", unsafe_allow_html=True)  # Horizontal black bar


    @property
    def metrics(self) -> list:
        """
        Returns a list of metrics available in the DescriptiveStats and FactorAnalysis classes.
        """
        metric_classes = [DescriptiveStats, FactorAnalysis]
        metrics_desc = []

        for cls in metric_classes:
            real_metrics = [
                name for name, obj in inspect.getmembers(cls, predicate=callable)
                if name.startswith("calculate")
            ]
            for metric in real_metrics:
                formatted_metric = metric[10:].replace('_', ' ')
                if formatted_metric != 'return' and formatted_metric != 'excess return':
                    metrics_desc.append(formatted_metric)

        return metrics_desc

    def get_fund_or_bench_name_from_folder(self,for_fund:bool) -> tuple:
        """
        Method that retrieves all files in the data folder to create the list of available funds
        or benchmarks depending on the boolean variable that modifies the method's behavior.

        Parameters
        ----------
        for_fund: bool
            Boolean variable that allows modifying the behavior of the method depending on whether it is called to generate the list of funds or the list of benchmarks.

        Returns
        ----------
        tuple :
            The list of funds or benchmarks that the user can choose from.
        """

        data_folder = self.finds_directory()  # Call to the method of the DataLoader class that retrieves the path to the data.
        print(data_folder)
        list=[]
        if for_fund:
            for file in os.listdir(data_folder):
                if "Factors" not in file and "tracker" not in file:
                    base_name = os.path.splitext(file)[0]
                    list.append(base_name)
        else:
            for file in os.listdir(data_folder):
                if "Factors" not in file and "tracker" in file:
                    base_name = os.path.splitext(file)[0]
                    list.append(base_name)

        if not list:
            raise DashBoardError.EmptyList(data_folder) # Exception raised if no fund or benchmark files matching the criteria are found.
        else:
            return list


    def select_input_data(self):
        """
        Displays the selection options for files, factors, and frequency via Streamlit.

        Returns:
        ----------
        None: Propose the choices in the sidebar of the Streamlit interface.

        """
        st.sidebar.title("Data Dashboard")
        if not self.funds: raise DashBoardError.AttributeError(self.funds) # Exception raised if the attribute is empty.
        #self.selected_fund = st.sidebar.selectbox("Select a fund.", self.funds)
        self.selected_fund =st.sidebar.multiselect("Funds", self.funds, default=self.funds)
        if not self.factors: raise DashBoardError.AttributeError(self.factors) # Exception raised if the attribute is empty.
        self.selected_factors = st.sidebar.multiselect("Factors", self.factors, default=self.factors)
        if not self.metrics: raise DashBoardError.AttributeError(self.metrics) # Exception raised if the attribute is empty.
        self.selected_metrics = st.sidebar.multiselect("Metrics", self.metrics, default=self.metrics)
        if not self.frequencies: raise DashBoardError.AttributeError(self.frequencies) # Exception raised if the attribute is empty.
        self.selected_frequency = st.sidebar.radio("Frequency", self.frequencies)
        if not self.benchmark: raise DashBoardError.AttributeError(self.benchmark) # Exception raised if the attribute is empty.
        self.selected_benchmark = st.sidebar.selectbox("Benchmark", self.benchmark)


    def load_data(self) -> pd.DataFrame:
        """
        Method that loads the data based on the user's choices, overriding the __init__ method
        to use the Database class and compile the data in the format suitable for analysis.

        Returns
        -------
        pd.DataFrame
            Returns the DataFrame containing the data, which is the data_base attribute of the DataLoader class.

        """
        if not self.selected_fund:
            st.warning("Please select a dataset fund.")
            raise DashBoardError.SelectedError("fund") #Exception raised if no fund has been selected by the user.

        if self.frequencies =="": raise DashBoardError.SelectedError('frequencies') #Exception raised if no frequencies has been selected by the user.

        #Overloading the init method to use the DataLoader class and retrieve the database.
        super().__init__(
            list_funds_name=self.selected_fund,
            freq=self.selected_frequency,
            fct=self.selected_factors,
            bench=self.selected_benchmark,
        )

        data = self.data_base
        self.selected_frequency = "d" if self.selected_frequency == "Daily" else "m"

        return data


    def compute_streamlit_graph(self, df, X, Y_list, container="main", exp_title=None, title=None,column=None):
        """
        Method for creating and displaying graphs on the Streamlit interface.
        It provides the ability to make plots with one or more curves.

        Parameters:
        ----------
        df : pd.DataFrame
            The original DataFrame containing the data.
        X : str
            The column name to use for the x-axis.
        Y_list : list of str
            A list of column names to use for the y-axis (multiple curves).
        container : str, optional
            The Streamlit container where the graph will be displayed. Options are 'main', 'sidebar', or 'expander'. Default is 'main'.
        title : str, optional
            The title for the graph. Default is None.

        Returns:
        ----------
        None: Displays the graph using Streamlit.
        """

        print(f"\n{title} Series")
        print(pd.concat([df.head(5), df.tail(5)]))

        if X =="Index":
            df["Index"] = df.index

        # Exception raised if the columns we want to display in the graph are not found in the provided dataframe.
        if X not in df.columns:
            raise DashBoardError.GraphMismatchError(X,df)
        for Y in Y_list:
            if Y not in df.columns:
                raise DashBoardError.GraphMismatchError(Y,df)

        df_streamlite = df[[X] + Y_list].copy()
        df_streamlite.set_index(X, inplace=True)

        if column:
            with column:
                if title:
                    st.subheader(title)
                st.line_chart(df_streamlite)
        else:
            if container == "main":
                display_area = st.container()
            elif container == "sidebar":
                display_area = st.sidebar
            elif container == "expander":
                display_area = st.expander(f"{exp_title}" if exp_title else "Metric graphic")
            else:
                raise DashBoardError.ContainerError(container)

            with display_area:
                if not exp_title and title:
                    st.subheader(title.title())
                st.line_chart(df_streamlite)


    def compute_streamlit_table(self, data, row_labels: tuple =None, col_labels: tuple =None, hide_index: bool = False):
        """
        Method that will model a DataFrame for display on Streamlit by creating a DataFrame with the provided data,
        either in the form of a list or an existing DataFrame, and modifying or creating column and row headers
        that will be displayed on Streamlit.

        Parameters:
        ----------
        data : list of list or pd.DataFrame
            The data to display in the table. Can be a 2D list or a DataFrame.
        row_labels : list of str, optional
            The labels for the rows. If None, no row labels will be displayed. Default is None.
        col_labels : list of str, optional
            The labels for the columns. If None, no column labels will be displayed. Default is None.
        position : str, optional
            The position of the table. Options are 'top-left', 'top-right', 'bottom-left', 'bottom-right'.
            Default is 'top-left'.

        Returns:
        ----------
        pd.DataFarame
             The DataFrame formatted with the correct row and column names for display.
        """
        # Create a DataFrame if the data is provided in the form of a list.
        if not isinstance(data, pd.DataFrame):
            df = pd.DataFrame(data)
        else:
            df = data

        if df is None :raise DashBoardError.StreamliteTableDataError(data)

        # Add row and column labels if specified.
        if row_labels is not None:
            try:
                df.index = row_labels
            except  Exception:
                raise DashBoardError.StreamliteTableLabelsError(len(df.index),len(row_labels),"row") # Exception raised if the number of row or column labels does not match the size of the data provided
        if col_labels is not None:
            try:
                df.columns = col_labels
            except  Exception:
                raise DashBoardError.StreamliteTableLabelsError(len(df.columns),len(col_labels),"column") # Exception raised if the number of row or column labels does not match the size of the data provided

            # Hide index if specified
        if hide_index:
            df = df.reset_index(drop=True)

        return df # Return the DataFrame modeled for Streamlit display.



    def display_data(self)-> pd.DataFrame:
        """
        Method that manages the call to data creation methods based on the user's choices, and returns the final DataFrame.

        Returns
        -------
        pd.DataFrame
            The DataFrame containing all the data from the selected fund, benchmark,
            and factors chosen by the user, along with the selected period.

        """
        df = self.load_data()
        if df is  None:
            raise DashBoardError.FinalDataBaseError() #  Exception raised if the dataframe retrieved by the Dashboard class is empty
        return df


    def display_streamlit_table(self, list_tbl: tuple, list_title:tuple):
        """
        Displays a list of Streamlit tables with layout management based on the number of columns in each table.
        Up to 2 tables can be displayed side by side, but no more.

        Parameters
        ----------
        list_tbl : tuple
            List of DataFrames formatted for display as tables on the Streamlit interface.
        list_title : tuple
            List of strings containing the titles of each table in the order they should be displayed on the interface.

        Returns
        ----------
        None: Displays the table in Streamlit.

        """

        tables = []

        if len(list_tbl) != len(list_title): raise DashBoardError.MismatchList(len(list_tbl),len(list_title))

        print(f"\n{list_title[0]}")
        print(list_tbl[0])

        for i, df in enumerate(list_tbl):
            tables.append((df, df.shape[1], list_title[i]))

        current_row = []
        total_columns_in_row = 0

        for table, col_count, title in tables:
            if col_count > 30: raise DashBoardError.MaxTableShapeError(title,col_count) #Exception raised if a table we wish to display exceeds the maximum number of columns (12).
            if total_columns_in_row + col_count <= 30: # Max 12 columns in total across the two tables per row.
                current_row.append((table, title))
                total_columns_in_row += col_count
            else:
                self.display_row(current_row)
                current_row = [(table, title)]
                total_columns_in_row = col_count

        # Display the last row.
        if current_row:
            self.display_row(current_row)

    def setup_page(self, title: str, background_color: str = "#FFFFFF", border_color: str = "#000000"):
        """
        Configure the Streamlit page with a centered title and customizable background and border colors.

        Parameters:
        ----------
        title : str
            The title to display at the top of the page.
        background_color : str, optional
            The background color for the page, specified in hexadecimal format. Default is white (#FFFFFF).
        border_color : str, optional
            The border color for the page, specified in hexadecimal format. Default is black (#000000).

        Returns:
        ----------
        None: Configures the Streamlit page appearance.
        """
        st.markdown(
            f"""
            <style>
                .stApp {{
                    background-color: {background_color};
                    border: 2px solid {border_color};
                    padding: 20px;
                    margin: 0;
                    box-sizing: border-box;
                }}
                .title {{
                    text-align: center;
                    font-size: 36px;
                    font-weight: bold;
                    margin-top: 0;
                    margin-bottom: 20px;
                }}
            </style>
            """,
            unsafe_allow_html=True
        )
        st.markdown(f'<div class="title">{title}</div>', unsafe_allow_html=True)

    def display_row(self, row:tuple):
        """
        Method for displaying tables row by row to have the tables side by side.

        Parameters
        ----------
        row : tuple
            List containing the tables to be displayed on the same row.

        Returns
        ----------
        None: Displays the table in Streamlit.
        """

        # CCreate a row of columns in Streamlit
        cols = st.columns(len(row))

        # Display each table in its own column
        for i, (table, title) in enumerate(row):
            with cols[i]:
                st.subheader(title)
                st.table(table)

    def compute_footer(self):
        """
        Method that models the footer of the Streamlit display.

        Returns
        ----------
            None: Add footer display to Streamlit.
        """
        st.markdown("<br><br><br>", unsafe_allow_html=True) #Space
        st.markdown("<hr style='border: 1px solid black; margin-top: 30px;'>", unsafe_allow_html=True) # Horizontal black bar

        col1,col2,col3 = st.columns([1,2,3])
        with col1:
            st.markdown("<u>Project made by :</u>", unsafe_allow_html=True)
            st.markdown("**Ryhan Chebrek**")
            st.markdown("**Matéo Molinaro**")
            st.markdown("**Théo Domingues**")
        with col2:
            st.markdown(f"<u>Last update :</u> **{datetime.datetime.now().strftime('%d/%m/%Y')}**",unsafe_allow_html=True)
            st.markdown("This project was completed under the supervision of **Benjamin Mat**.")
            st.markdown("*Past performance is not indicative of future results.*")
        with col3:
            st.markdown("*Powered by the Paris Dauphine University*")
            image = Image.open('Image/Dauphine_logo.jpg')
            image = image.convert("RGBA")
            st.image(image, caption='', width=50)

    def run(self):
        """
        Main method that manages the calls to methods when the user decides to initiate the analysis by pressing the button.

        Returns
        ----------
        None: Update the Streamlit interface with the results.
        """
        self.setup_page(title="Investment Analysis Dashboard", background_color="#F5F5F5", border_color="#FF5733")
        self.upload_file()
        self.select_input_data()

        if st.sidebar.button("Launch"):
            data = self.display_data()

            self.setup_page(title="Analysis", background_color="#F5F5F5", border_color="#FF5733")
            portfolio_selection = CompositeFund.from_dataframe(data,self.selected_fund,self.selected_benchmark,self.selected_riskfree,
                                                               self.selected_factors,self.selected_frequency[0])

            df_metrics, metrics_dict = portfolio_selection.display_metrics([s.replace(' ','_') for s in self.selected_metrics])

            df_metrics_display = self.compute_streamlit_table(df_metrics)
            self.display_streamlit_table(list_tbl=[df_metrics_display], list_title=["Single Metrics"])

            columns = []
            counter = 0
            for metric_name, metrics_df in metrics_dict.items():

                if counter % 2 == 0:
                    col1, col2 = st.columns(2)
                    columns = [col1, col2]

                col = columns[counter % 2]
                adj_metric_name = metric_name.replace('_', ' ')
                self.compute_streamlit_graph(metrics_df, "Index", metrics_df.columns.tolist(),
                                             exp_title=metric_name.replace('_', ' '), title=adj_metric_name, column=col)
                counter += 1

            self.compute_footer()

if __name__ == "__main__":
    dashboard = Dashboard()
    dashboard.run()



