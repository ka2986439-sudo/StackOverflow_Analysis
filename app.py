
import hashlib

import streamlit as st
import pandas as pd

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Stack Overflow Analytics",
    page_icon="📊",
    layout="wide"
)

# ==================================================
# 2. IMPORT MODULES
# ==================================================

from modules.data_utils import detect_data_types

from modules.dashboard import show_dashboard
from modules.data_explorer import show_data_explorer
from modules.data_cleaning import show_data_cleaning
from modules.eda import show_eda
from modules.visualization import show_visualization
from modules.preprocessing import show_preprocessing
from modules.export import show_export


# ==================================================
# 3. CUSTOM STYLE
# ==================================================

st.markdown("""
<style>
.main {
    background-color: #0E1117;
}

h1, h2, h3 {
    color: #FFFFFF;
}

div[data-testid="stMetric"] {
    background-color: #1E293B;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #334155;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 4. HEADER
# ==================================================

st.title("📊 Stack Overflow Developer Survey Analytics")

st.markdown("""
Welcome to the Automated Data Analysis & Visualization Platform.

Upload your dataset to explore, clean, analyze and visualize your data.
""")


# ==================================================
# 5. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("📊 Analytics Platform")

page = st.sidebar.selectbox(
    "Navigation",
    [
        "Dashboard",
        "Data Explorer",
        "Data Cleaning",
        "Exploratory Data Analysis",
        "Visualization",
        "Data Preprocessing",
        "Export & Download"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info("Automated Data Analysis Platform")


# ==================================================
# 6. DATASET UPLOAD
# ==================================================

st.header("📁 Upload Dataset")

uploaded_file = st.file_uploader(
    "Choose a CSV or Excel file",
    type=["csv", "xlsx", "xls"],
    key="main_dataset_uploader"
)

if uploaded_file is None:

    st.info("Please upload a CSV or Excel dataset to start.")

    st.stop()


# ==================================================
# 7. READ UPLOADED DATA
# ==================================================

try:

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.md5(file_bytes).hexdigest()

    if uploaded_file.name.lower().endswith(".csv"):

        uploaded_df = pd.read_csv(uploaded_file)

        dataset_key = (
            uploaded_file.name,
            file_hash,
            "CSV"
        )

    else:

        excel_file = pd.ExcelFile(uploaded_file)

        sheet_names = excel_file.sheet_names

        selected_sheet = st.selectbox(
            "Select Excel Sheet",
            sheet_names,
            key="excel_sheet_selector"
        )

        uploaded_df = pd.read_excel(
            excel_file,
            sheet_name=selected_sheet
        )

        dataset_key = (
            uploaded_file.name,
            file_hash,
            selected_sheet
        )

except Exception as error:

    st.error(f"Error reading dataset: {error}")

    st.stop()


# ==================================================
# 8. INITIALIZE SESSION STATE
# ==================================================

if (
    "dataset_key" not in st.session_state
    or st.session_state["dataset_key"] != dataset_key
):

    st.session_state["dataset_key"] = dataset_key

    st.session_state["original_df"] = uploaded_df.copy()

    st.session_state["cleaned_df"] = uploaded_df.copy()

    st.session_state.pop("scaled_df", None)

    st.session_state.pop("encoded_df", None)

    st.session_state["use_cleaned_dataset"] = False


# ==================================================
# 9. ORIGINAL AND CLEANED DATASETS
# ==================================================

original_df = st.session_state["original_df"]

current_df = st.session_state["cleaned_df"]


# ==================================================
# 10. USE CLEANED DATASET OPTION
# ==================================================

use_cleaned = st.sidebar.checkbox(
    "Use Cleaned Dataset",
    value=st.session_state.get(
        "use_cleaned_dataset",
        False
    ),
    key="use_cleaned_checkbox"
)

st.session_state["use_cleaned_dataset"] = use_cleaned

if use_cleaned:

    active_df = current_df

    st.sidebar.success("Using Cleaned Dataset")

else:

    active_df = original_df

    st.sidebar.info("Using Original Dataset")


# ==================================================
# 11. DATA TYPE DETECTION
# ==================================================

(
    numeric_df,
    detected_numeric_columns,
    analysis_columns,
    categorical_columns
) = detect_data_types(active_df)


# ==================================================
# 12. DATASET INFORMATION
# ==================================================

total_rows = len(active_df)

total_columns = len(active_df.columns)

missing_values = int(
    active_df.isnull().sum().sum()
)

duplicate_rows = int(
    active_df.duplicated().sum()
)


# ==================================================
# 13. DATASET STATUS
# ==================================================

st.sidebar.markdown("---")

st.sidebar.subheader("Dataset Information")

st.sidebar.write(f"Rows: {total_rows:,}")

st.sidebar.write(f"Columns: {total_columns:,}")

st.sidebar.write(
    f"Numerical Columns: {len(detected_numeric_columns)}"
)

st.sidebar.write(
    f"Categorical Columns: {len(categorical_columns)}"
)


# ==================================================
# 14. PAGE ROUTING
# ==================================================

if page == "Dashboard":

    show_dashboard(
        active_df,
        total_rows,
        total_columns,
        missing_values,
        duplicate_rows,
        detected_numeric_columns,
        categorical_columns
    )


elif page == "Data Explorer":

    show_data_explorer(
        active_df,
        detected_numeric_columns
    )


elif page == "Data Cleaning":

    show_data_cleaning(
        current_df,
        analysis_columns,
        original_df
    )


elif page == "Exploratory Data Analysis":

    show_eda(
        numeric_df,
        analysis_columns,
        categorical_columns,
        active_df
    )


elif page == "Visualization":

    show_visualization(
        numeric_df,
        analysis_columns,
        categorical_columns,
        active_df
    )


elif page == "Data Preprocessing":

    show_preprocessing(
        active_df,
        numeric_df,
        analysis_columns,
        categorical_columns
    )


elif page == "Export & Download":

    show_export(
        original_df,
        active_df
    )


# ==================================================
# 15. FOOTER
# ==================================================

st.markdown("---")

st.caption(
    "Automated Data Analysis & Visualization Platform | "
    "Stack Overflow Developer Survey"
)
