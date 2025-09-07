# Portfolio Analysis Framework

## Project Objective

The goal of this project is to provide a portfolio analysis framework for evaluating investment funds based on different financial metrics. The framework is built using an object-oriented programming (OOP) approach to make the analysis flexible and modular. It allows performing factor regression-based analyses, descriptive statistics, and visualizations in the form of interactive graphs.

### Project Structure

The project is organized as follows:
```bash

#Project/ 
#│ 
#├── data/ # Excel files containing fund data 
#│ ├── AQR Large Cap Multi-Style Fund Daily Price History.csv
#│ ├── Betting Against Beta Equity Factors Daily.xlsx
#│ ├── Betting Against Beta Equity Factors Monthly.xlsx
#│ ├── JPMorgan Funds - America Equity Fund.xlsx
#│ ├── S&P 500 tracker.csv
#│ └── Schroder International Selection Fund Global Sustainable Growth C Accumulation USD.csv
#├── Image/
#│ └── Dauphine_logo.jpg/ # JPG added to the streamlit signature
#├── modules/ # Modules containing the core project logic 
#│ ├── my_package/ # Main folder containing analysis modules 
#│ │ ├── __init__.py/ 
#│ │ ├── analysis.py/ # Financial data analysis 
#│ │ ├── dashboard.py/ # User interface (via Streamlit) 
#│ │ ├── data_checks.py/ # Data validation and verification 
#│ │ ├── database.py/ # Data management and storage 
#│ │ ├── exceptions.py/ # Error and exception handling 
#│ │ └── investment_entities.py/ # Investment entities and fund management 
#│ ├── scripts/ # Folder containing execution scripts 
#│ │ ├── __init__.py/ 
#│ │ ├── main_streamlit.py # Launching the Streamlit interface 
#│ │ └── unit_tests.py # Unit tests to validate proper functionality 
#│ └── tests/ # Folder containing unit tests 
#│   ├── __init__.py/ 
#│   ├── test_analysis.py 
#│   ├── test_dashboard.py 
#│   ├── test_database.py 
#│   └── test_investment_entities.py 
#├── requirements.txt
#└── README.md # This file
```

## Running the Code

### Installing Dependencies

Before running the project, ensure the necessary dependencies are installed. You can install the required libraries by using the `requirements.txt` file or by running the following command:
```bash
pip install -r requirements.txt
```
To run the code and access the Streamlit interface, simply execute the `main_streamlit.py`script located in `modules/my_package/scripts/main_streamlit.py`

This will start the Streamlit interface in your browser, where you can:

- Select from the three available investment funds: *JPMorgan*, *Schroder*, or *AQR*.
- Choose the metrics to display (all available functions in the analysis module).
- Select the data frequency: *Daily* or *Monthly*.
- Choose the factors to use for regression statistics from the following: *HML FF*, *MKT*, *HML DEVIL*, *UMD*, and *SMB*.
- Eventually upload your own benchmark file that complies with the import criteria specified in the Streamlit interface.

## Graphs and Visualizations
Once the selections are made, Streamlit generates metrics table and interactive graphs, including:

- <u>Single metrics table:</u> A table showing the value of the selected metrics which returns a single point.
- <u>Time Series:</u> Graphs showing the evolution of the fund returns based on the selected metrics.
- <u>Factor Contributions:</u> Displays each factor's contribution to the fund's return as a percentage. For example, if the contribution of *MKT* is **60%**, this means that **60%** of the fund's return comes from the MKT factor.
- <u>Regression Coefficients:</u> Displays the linear regression coefficients estimated for each factor at a given time. For example, a coefficient of **1.2** for *MKT* means that if *MKT* increases by **1**, the portfolio return will increase by **1.2**.
- The graphs also include cumulative performance, rolling data requiring an observation window, and visualizations of regression coefficient dynamics.

### Descriptive Statistics
The project includes descriptive statistics provided as a factory class. These classes generate standardized DataFrames for easy manipulation and analysis of the data. Descriptive statistics include indicators such as volatility, excess return, sharpe ratio and more.

### Investment Entities Management
The investment_entities module is dedicated to managing the investment entities. It allows organizing and efficiently handling data related to the different funds (e.g., *AQR*, *JPMorgan*, *Schroder*) throughout the analysis. It plays a central role in the project’s object-oriented structure.
The classes mainly employs get methods to reach the Descriptive Stats & Factor Analysis functions to better communicate between both classes.

### Unit Tests
Unit tests have been added to ensure that each component of the code functions as expected. The tests are organized in the tests folder, and you can run them all easily using the following `unit_tests.py` script located in:
`modules/my_package/scripts/unit_tests.py`

This will execute all the unit tests for the classes defined in the project, including:

- `test_analysis.py`: Tests for analysis functions.
- `test_dashboard.py`: Tests for the Streamlit interface.
- `test_database.py`: Tests for database management.
- `test_investment_entities.py`: Tests for investment entities.

## Code Specifications
- <u>Object-Oriented Programming (OOP):</u> The code is designed in a modular and object-oriented way to ensure scalability and maintainability. Each component (such as data analysis or investment entity management) is encapsulated in a (factory) class, making it easy to manage the responsibilities and interactions between different parts of the code.

- <u>Streamlit Interface:</u> The Streamlit user interface provides an interactive and flexible experience. Users can easily test different metrics, funds, and regression options via simple controls in the browser.

- <u>Modularity:</u> The project is structured to allow easy extension. For example, if you want to add a new fund or metric, you can simply add a new method in the corresponding module with respects to the class characteristics, input and output types.

## About
This project aims to provide an advanced financial analysis solution for evaluating investment funds. By using regression techniques and descriptive statistics, it offers a clear and detailed overview of the selected funds' performance.
The project was made by **Ryhan Chebrek**, **Matéo Molinaro** and **Théo Domingues** with the purpose to create a robust framework for portfolio analysis under the direction of **Benjamin Mat**.