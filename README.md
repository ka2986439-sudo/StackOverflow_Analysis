# Stack Overflow Developer Survey Analytics

## Project Overview
Stack Overflow Developer Survey Analytics is a dynamic web-based application built with Python and Streamlit. It allows users to upload datasets, clean and preprocess data, perform exploratory data analysis, and create interactive visualizations.

## Project Objectives
- Upload CSV and Excel datasets.
- Explore dataset dimensions, columns, and data types.
- Detect and handle missing values and duplicate records.
- Detect outliers using the IQR method.
- Perform exploratory data analysis and statistical summaries.
- Apply data preprocessing techniques.
- Generate interactive charts.
- Export processed data and analysis reports.

## Technologies Used
- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- Matplotlib
- Seaborn
- Scikit-learn
- OpenPyXL

## Main Features

### 1. Dashboard
Displays dataset statistics, including rows, columns, missing values, duplicates, and column types.

### 2. Data Explorer
Allows users to inspect dataset columns, data types, and records.

### 3. Data Cleaning
Supports missing-value handling, duplicate detection and removal, data type conversion, and IQR outlier detection.

### 4. Exploratory Data Analysis (EDA)
Provides descriptive statistics, frequency analysis, grouping, aggregation, and correlation analysis.

### 5. Data Visualization
Supports:
- Histogram
- Bar Chart
- Pie Chart
- Box Plot
- Scatter Plot
- Line Chart
- Correlation Heatmap

### 6. Data Preprocessing
Includes:
- Label Encoding
- One-Hot Encoding
- StandardScaler
- MinMaxScaler

### 7. Export and Download
Allows users to export processed datasets and reports in supported formats.

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/ka2986439-sudo/StackOverflow_Analysis.git
```

2. Navigate to the project folder:

```bash
cd StackOverflow_Analysis
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
streamlit run app.py
```

## Dataset Compatibility
The application was tested with:
- Stack Overflow Developer Survey dataset (Excel).
- Retail Sales test dataset (CSV).

The application can process different datasets without requiring source-code modifications.

## Project Structure

```text
StackOverflow_Analysis/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
├── outputs/
└── pages/
```

## Author
Developed as an academic data analysis project.
