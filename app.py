
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import io

from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Stack Overflow Analytics",
    page_icon="📊",
    layout="wide"
)


# ==================================================
# 2. CUSTOM STYLE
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
# 3. HEADER
# ==================================================

st.title("📊 Stack Overflow Developer Survey Analytics")

st.markdown("""
Welcome to the Automated Data Analysis & Visualization Platform.

Upload your dataset to explore, clean, analyze and visualize your data.
""")


# ==================================================
# 4. SIDEBAR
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
# 5. HELPER FUNCTIONS
# ==================================================

def detect_data_types(data):

    numeric_data = data.copy()
    detected_numeric = []

    for col in data.columns:

        if pd.api.types.is_numeric_dtype(data[col]):

            numeric_data[col] = pd.to_numeric(
                data[col],
                errors="coerce"
            )

            detected_numeric.append(col)
            continue

        converted = pd.to_numeric(
            data[col],
            errors="coerce"
        )

        valid_values = data[col].notna().sum()

        if valid_values > 0:

            conversion_ratio = (
                converted.notna().sum() / valid_values
            )

            if conversion_ratio >= 0.80:

                numeric_data[col] = converted
                detected_numeric.append(col)

    analysis_columns = [
        col for col in detected_numeric
        if "id" not in str(col).lower()
    ]

    categorical_columns = [
        col for col in data.columns
        if col not in detected_numeric
    ]

    return (
        numeric_data,
        detected_numeric,
        analysis_columns,
        categorical_columns
    )


def get_csv_bytes(data):

    return data.to_csv(
        index=False
    ).encode("utf-8-sig")


def get_excel_bytes(data):

    output = io.BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        data.to_excel(
            writer,
            index=False,
            sheet_name="Exported Data"
        )

    output.seek(0)

    return output.getvalue()


# ==================================================
# 6. DATASET UPLOAD
# ==================================================

st.header("📁 Upload Dataset")

uploaded_file = st.file_uploader(
    "Choose a CSV or Excel file",
    type=["csv", "xlsx", "xls"]
)


if uploaded_file is not None:

    try:

        # --------------------------------------------------
        # Read CSV or Excel
        # --------------------------------------------------

        selected_sheet_name = "CSV"

        if uploaded_file.name.lower().endswith(".csv"):

            df = pd.read_csv(uploaded_file)

        else:

            excel_file = pd.ExcelFile(uploaded_file)

            selected_sheet_name = st.selectbox(
                "Select Excel Sheet",
                excel_file.sheet_names
            )

            df = pd.read_excel(
                excel_file,
                sheet_name=selected_sheet_name
            )

        if df.empty:

            st.warning("The uploaded dataset is empty.")
            st.stop()

        st.success("Dataset uploaded successfully!")

        # ==================================================
        # 7. SESSION STATE - PRESERVE CLEANING OPERATIONS
        # ==================================================

        dataset_key = (
            f"{uploaded_file.name}_"
            f"{uploaded_file.size}_"
            f"{selected_sheet_name}"
        )

        # Initialize only when a new dataset is uploaded

        if st.session_state.get("dataset_key") != dataset_key:

            st.session_state["dataset_key"] = dataset_key

            st.session_state["original_df"] = df.copy()

            st.session_state["cleaned_df"] = df.copy()

            for key in [
                "scaled_df",
                "encoded_df",
                "current_chart"
            ]:

                st.session_state.pop(key, None)

        # Original dataset

        original_df = st.session_state[
            "original_df"
        ].copy()

        # Latest cleaned dataset

        current_df = st.session_state[
            "cleaned_df"
        ].copy()

        # Choose dataset for analysis

        use_cleaned_data = st.sidebar.checkbox(
            "Use Cleaned Dataset",
            value=True,
            help="Uncheck to explore the original uploaded dataset."
        )

        if use_cleaned_data:

            active_df = current_df.copy()

        else:

            active_df = original_df.copy()

        # ==================================================
        # 8. AUTOMATIC DATA TYPE DETECTION
        # ==================================================

        (
            numeric_df,
            detected_numeric_columns,
            analysis_columns,
            categorical_columns
        ) = detect_data_types(active_df)

        total_rows = len(active_df)

        total_columns = len(active_df.columns)

        missing_values = int(
            active_df.isnull().sum().sum()
        )

        duplicate_rows = int(
            active_df.duplicated().sum()
        )

        # ==================================================
        # 9. DASHBOARD
        # ==================================================

        if page == "Dashboard":

            st.header("📈 Dashboard Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Rows",
                f"{total_rows:,}"
            )

            col2.metric(
                "Total Columns",
                f"{total_columns:,}"
            )

            col3.metric(
                "Missing Values",
                f"{missing_values:,}"
            )

            col4.metric(
                "Duplicate Rows",
                f"{duplicate_rows:,}"
            )

            st.markdown("---")

            col5, col6, col7 = st.columns(3)

            col5.metric(
                "Numerical Columns",
                len(detected_numeric_columns)
            )

            col6.metric(
                "Categorical Columns",
                len(categorical_columns)
            )

            col7.metric(
                "Unique Values",
                f"{active_df.nunique().sum():,}"
            )

            st.markdown("---")

            st.subheader("📊 Dataset Information")

            info1, info2 = st.columns(2)

            with info1:

                st.write(f"Rows: {total_rows:,}")
                st.write(f"Columns: {total_columns:,}")

            with info2:

                st.write(
                    f"Numerical: {len(detected_numeric_columns)}"
                )

                st.write(
                    f"Categorical: {len(categorical_columns)}"
                )

            # Top Countries

            country_col = next(
                (
                    c for c in active_df.columns
                    if str(c).lower() == "country"
                ),
                None
            )

            if country_col:

                st.subheader("🌍 Top 10 Countries")

                country_counts = (
                    active_df[country_col]
                    .dropna()
                    .value_counts()
                    .head(10)
                    .reset_index()
                )

                country_counts.columns = [
                    "Country",
                    "Responses"
                ]

                fig = px.bar(
                    country_counts,
                    x="Country",
                    y="Responses",
                    title="Top 10 Countries by Responses"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # Professional Roles

            role_col = next(
                (
                    c for c in active_df.columns
                    if str(c).lower() == "role"
                ),
                None
            )

            if role_col:

                st.subheader("💻 Professional Roles")

                role_counts = (
                    active_df[role_col]
                    .dropna()
                    .value_counts()
                    .head(10)
                    .reset_index()
                )

                role_counts.columns = [
                    "Role",
                    "Responses"
                ]

                fig = px.pie(
                    role_counts,
                    names="Role",
                    values="Responses",
                    title="Professional Roles"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        # ==================================================
        # 10. DATA EXPLORER
        # ==================================================

        elif page == "Data Explorer":

            st.header("🔍 Data Explorer")

            st.subheader("Dataset Preview")

            st.caption("First 20 rows")

            st.dataframe(
                active_df.head(20),
                use_container_width=True
            )

            st.subheader("Last 20 Rows")

            st.dataframe(
                active_df.tail(20),
                use_container_width=True
            )

            st.subheader("Column Information")

            column_info = pd.DataFrame({

                "Column": active_df.columns,

                "Original Data Type":
                    active_df.dtypes.astype(str).values,

                "Detected Type": [
                    "Numerical"
                    if c in detected_numeric_columns
                    else "Categorical"
                    for c in active_df.columns
                ],

                "Missing Values":
                    active_df.isnull().sum().values,

                "Missing Percentage": (
                    active_df.isnull().mean().values * 100
                ).round(2),

                "Unique Values":
                    active_df.nunique().values

            })

            st.dataframe(
                column_info,
                use_container_width=True
            )

            st.subheader("Descriptive Statistics")

            if detected_numeric_columns:

                stats = numeric_df[
                    detected_numeric_columns
                ].describe().transpose()

                st.dataframe(
                    stats,
                    use_container_width=True
                )

            else:

                st.info("No numerical columns found.")

            st.subheader("Categorical Statistics")

            if categorical_columns:

                categorical_stats = active_df[
                    categorical_columns
                ].describe().transpose()

                st.dataframe(
                    categorical_stats,
                    use_container_width=True
                )

            else:

                st.info("No categorical columns found.")

        # ==================================================
        # 11. DATA CLEANING
        # ==================================================

        elif page == "Data Cleaning":

            st.header("🧹 Data Cleaning")

            st.write(
                "Clean missing values, duplicates, data types and outliers."
            )

            st.info(
                "Cleaning operations are saved automatically "
                "and preserved between operations."
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Current Rows",
                f"{len(current_df):,}"
            )

            col2.metric(
                "Missing Values",
                f"{current_df.isnull().sum().sum():,}"
            )

            col3.metric(
                "Duplicate Rows",
                f"{current_df.duplicated().sum():,}"
            )

            st.markdown("---")

            # Missing Values Analysis

            st.subheader("Missing Values Analysis")

            missing_info = pd.DataFrame({

                "Column": current_df.columns,

                "Missing Values":
                    current_df.isnull().sum().values,

                "Missing Percentage": (
                    current_df.isnull().mean().values * 100
                ).round(2)

            })

            st.dataframe(
                missing_info,
                use_container_width=True
            )

            st.markdown("---")

            # Missing Values Handling

            st.subheader("Handle Missing Values")

            strategy = st.selectbox(
                "Choose a strategy",
                [
                    "Keep Original Data",
                    "Remove Rows with Missing Values",
                    "Fill Numerical with Mean",
                    "Fill Numerical with Median",
                    "Fill Missing Values with Mode"
                ],
                key="clean_missing_strategy"
            )

            st.markdown("---")

            # Duplicate Rows

            st.subheader("Duplicate Rows")

            detected_duplicates = int(
                current_df.duplicated().sum()
            )

            st.write(
                f"Detected Duplicate Rows: {detected_duplicates:,}"
            )

            remove_duplicates = st.checkbox(
                "Remove Duplicate Rows",
                key="clean_remove_duplicates"
            )

            st.markdown("---")

            # Data Type Conversion

            st.subheader("🔄 Data Type Conversion")

            convert_column = st.selectbox(
                "Select Column to Convert",
                current_df.columns,
                key="clean_convert_column"
            )

            target_type = st.selectbox(
                "Choose New Data Type",
                [
                    "No Conversion",
                    "Numeric",
                    "Integer",
                    "Text",
                    "Category",
                    "Date/Time",
                    "Boolean"
                ],
                index=0,
                key="clean_target_type"
            )

            st.write(
                f"Current Data Type: {current_df[convert_column].dtype}"
            )

            convert_data_type = st.checkbox(
                "Apply Data Type Conversion",
                key="clean_apply_conversion"
            )

            st.markdown("---")

            # Outlier Detection

            st.subheader("Outlier Detection (IQR)")

            outlier_columns = st.multiselect(
                "Select Numerical Columns to Check",
                analysis_columns,
                key="clean_outlier_columns"
            )

            remove_outliers = st.checkbox(
                "Remove Rows Containing Selected Outliers",
                key="clean_remove_outliers"
            )

            st.markdown("---")

            # Apply Cleaning

            if st.button(
                "Apply Cleaning",
                type="primary"
            ):

                # Start from latest cleaned dataset

                cleaned_df = st.session_state[
                    "cleaned_df"
                ].copy()

                rows_before_cleaning = len(cleaned_df)

                conversion_errors = 0

                conversion_message = None

                # --------------------------------------------------
                # 1. DATA TYPE CONVERSION
                # --------------------------------------------------

                if (
                    convert_data_type
                    and target_type != "No Conversion"
                ):

                    try:

                        if target_type == "Numeric":

                            converted = pd.to_numeric(
                                cleaned_df[convert_column],
                                errors="coerce"
                            )

                            conversion_errors = int(
                                (
                                    cleaned_df[convert_column].notna()
                                    & converted.isna()
                                ).sum()
                            )

                            cleaned_df[convert_column] = converted

                        elif target_type == "Integer":

                            converted = pd.to_numeric(
                                cleaned_df[convert_column],
                                errors="coerce"
                            )

                            conversion_errors = int(
                                (
                                    cleaned_df[convert_column].notna()
                                    & converted.isna()
                                ).sum()
                            )

                            cleaned_df[convert_column] = (
                                converted.round().astype("Int64")
                            )

                        elif target_type == "Text":

                            cleaned_df[convert_column] = (
                                cleaned_df[convert_column].astype("string")
                            )

                        elif target_type == "Category":

                            cleaned_df[convert_column] = (
                                cleaned_df[convert_column].astype("category")
                            )

                        elif target_type == "Date/Time":

                            converted = pd.to_datetime(
                                cleaned_df[convert_column],
                                errors="coerce"
                            )

                            conversion_errors = int(
                                (
                                    cleaned_df[convert_column].notna()
                                    & converted.isna()
                                ).sum()
                            )

                            cleaned_df[convert_column] = converted

                        elif target_type == "Boolean":

                            boolean_map = {
                                "true": True,
                                "false": False,
                                "1": True,
                                "0": False,
                                "yes": True,
                                "no": False
                            }

                            normalized = (
                                cleaned_df[convert_column]
                                .astype("string")
                                .str.strip()
                                .str.lower()
                            )

                            converted = normalized.map(boolean_map)

                            conversion_errors = int(
                                (
                                    cleaned_df[convert_column].notna()
                                    & converted.isna()
                                ).sum()
                            )

                            cleaned_df[convert_column] = (
                                converted.astype("boolean")
                            )

                        conversion_message = (
                            f"{convert_column} converted to "
                            f"{target_type} successfully!"
                        )

                    except Exception as e:

                        st.error(
                            f"Data type conversion failed: {e}"
                        )

                # --------------------------------------------------
                # 2. MISSING VALUES HANDLING
                # --------------------------------------------------

                if strategy == "Remove Rows with Missing Values":

                    cleaned_df = cleaned_df.dropna()

                elif strategy in [
                    "Fill Numerical with Mean",
                    "Fill Numerical with Median"
                ]:

                    for col in cleaned_df.columns:

                        values = pd.to_numeric(
                            cleaned_df[col],
                            errors="coerce"
                        )

                        valid_count = cleaned_df[col].notna().sum()

                        if valid_count > 0:

                            ratio = (
                                values.notna().sum() / valid_count
                            )

                            is_numeric = (
                                ratio >= 0.80
                                or pd.api.types.is_numeric_dtype(
                                    cleaned_df[col]
                                )
                            )

                            if is_numeric:

                                if strategy == "Fill Numerical with Mean":

                                    fill_value = values.mean()

                                else:

                                    fill_value = values.median()

                                if pd.notna(fill_value):

                                    cleaned_df[col] = (
                                        values.fillna(fill_value)
                                    )

                elif strategy == "Fill Missing Values with Mode":

                    for col in cleaned_df.columns:

                        mode_values = cleaned_df[col].mode(
                            dropna=True
                        )

                        if not mode_values.empty:

                            cleaned_df[col] = (
                                cleaned_df[col].fillna(
                                    mode_values.iloc[0]
                                )
                            )

                # --------------------------------------------------
                # 3. REMOVE DUPLICATES
                # --------------------------------------------------

                if remove_duplicates:

                    cleaned_df = (
                        cleaned_df.drop_duplicates().copy()
                    )

                # --------------------------------------------------
                # 4. IQR OUTLIER DETECTION
                # --------------------------------------------------

                outlier_summary = []

                if outlier_columns:

                    outlier_mask = pd.Series(
                        False,
                        index=cleaned_df.index
                    )

                    for col in outlier_columns:

                        if col not in cleaned_df.columns:
                            continue

                        values = pd.to_numeric(
                            cleaned_df[col],
                            errors="coerce"
                        )

                        valid_values = values.dropna()

                        if len(valid_values) < 4:
                            continue

                        q1 = valid_values.quantile(0.25)

                        q3 = valid_values.quantile(0.75)

                        iqr = q3 - q1

                        lower = q1 - 1.5 * iqr

                        upper = q3 + 1.5 * iqr

                        column_outliers = (
                            (values < lower) |
                            (values > upper)
                        ).fillna(False)

                        count = int(
                            column_outliers.sum()
                        )

                        outlier_summary.append({

                            "Column": col,

                            "Lower Bound": lower,

                            "Upper Bound": upper,

                            "Outliers": count

                        })

                        outlier_mask = (
                            outlier_mask | column_outliers
                        )

                    if remove_outliers:

                        cleaned_df = cleaned_df.loc[
                            ~outlier_mask
                        ].copy()

                # --------------------------------------------------
                # 5. SAVE CLEANED DATASET
                # --------------------------------------------------

                st.session_state["cleaned_df"] = (
                    cleaned_df.copy()
                )

                # Reset old preprocessing results

                st.session_state.pop("scaled_df", None)

                st.session_state.pop("encoded_df", None)

                st.success("Cleaning operation completed!")

                if conversion_message:

                    st.success(conversion_message)

                elif target_type == "No Conversion":

                    st.info(
                        "No data type conversion was performed."
                    )

                # --------------------------------------------------
                # DISPLAY RESULTS
                # --------------------------------------------------

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Rows Before Cleaning",
                    f"{rows_before_cleaning:,}"
                )

                col2.metric(
                    "Remaining Rows",
                    f"{len(cleaned_df):,}"
                )

                col3.metric(
                    "Removed Rows",
                    f"{rows_before_cleaning - len(cleaned_df):,}"
                )

                st.write(
                    "Remaining Missing Values: "
                    f"{cleaned_df.isnull().sum().sum():,}"
                )

                st.write(
                    "Remaining Duplicate Rows: "
                    f"{cleaned_df.duplicated().sum():,}"
                )

                if convert_data_type and target_type != "No Conversion":

                    st.write(
                        f"Conversion Errors: {conversion_errors:,}"
                    )

                    st.write(
                        "New Data Type: "
                        f"{cleaned_df[convert_column].dtype}"
                    )

                if outlier_summary:

                    st.subheader("Outlier Summary")

                    st.dataframe(
                        pd.DataFrame(outlier_summary),
                        use_container_width=True
                    )

                st.subheader("Cleaned Dataset Preview")

                st.dataframe(
                    cleaned_df.head(10),
                    use_container_width=True
                )

                st.subheader("Updated Column Data Types")

                updated_types = (
                    cleaned_df.dtypes.astype(str)
                    .rename("Data Type")
                    .reset_index()
                )

                updated_types.columns = [
                    "Column",
                    "Data Type"
                ]

                st.dataframe(
                    updated_types,
                    use_container_width=True
                )

            # Reset Dataset

            st.markdown("---")

            st.subheader("Reset Cleaning")

            if st.button(
                "Restore Original Dataset",
                type="secondary"
            ):

                st.session_state["cleaned_df"] = (
                    original_df.copy()
                )

                st.session_state.pop("scaled_df", None)

                st.session_state.pop("encoded_df", None)

                st.success(
                    "Original dataset restored successfully!"
                )

                st.rerun()

        # ==================================================
        # 12. EXPLORATORY DATA ANALYSIS
        # ==================================================

        elif page == "Exploratory Data Analysis":

            st.header("📊 Exploratory Data Analysis")

            # Statistical Summary

            if analysis_columns:

                selected_column = st.selectbox(
                    "Select Numerical Column",
                    analysis_columns
                )

                series = numeric_df[
                    selected_column
                ].dropna()

                if not series.empty:

                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        "Mean",
                        f"{series.mean():,.2f}"
                    )

                    c2.metric(
                        "Median",
                        f"{series.median():,.2f}"
                    )

                    c3.metric(
                        "Std Deviation",
                        f"{series.std():,.2f}"
                    )

                    st.subheader("Statistical Summary")

                    st.dataframe(
                        series.describe().to_frame(
                            name="Value"
                        ),
                        use_container_width=True
                    )

                    mode_values = series.mode()

                    st.write(
                        f"Mode: {mode_values.iloc[0] if not mode_values.empty else 'N/A'}"
                    )

                    st.write(
                        f"Minimum: {series.min():,.2f}"
                    )

                    st.write(
                        f"Maximum: {series.max():,.2f}"
                    )

                else:

                    st.info(
                        "The selected column has no valid numeric values."
                    )

            else:

                st.warning("No numerical columns found.")

            # Correlation Analysis

            if len(analysis_columns) >= 2:

                st.subheader("Correlation Analysis")

                corr = numeric_df[
                    analysis_columns
                ].corr()

                fig = px.imshow(
                    corr,
                    text_auto=True,
                    aspect="auto",
                    title="Correlation Heatmap",
                    color_continuous_scale="RdBu_r"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # Frequency Distribution

            st.markdown("---")

            st.subheader("📊 Frequency Distribution")

            if categorical_columns:

                frequency_column = st.selectbox(
                    "Select Categorical Column",
                    categorical_columns,
                    key="frequency_column"
                )

                frequency_data = (
                    active_df[frequency_column]
                    .fillna("Missing")
                    .value_counts()
                    .reset_index()
                )

                frequency_data.columns = [
                    "Category",
                    "Frequency"
                ]

                st.dataframe(
                    frequency_data,
                    use_container_width=True
                )

                fig = px.bar(
                    frequency_data.head(20),
                    x="Category",
                    y="Frequency",
                    title=f"Frequency Distribution of {frequency_column}"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info("No categorical columns available.")

            # Group By and Aggregation

            st.markdown("---")

            st.subheader("Group By and Aggregation")

            if categorical_columns and analysis_columns:

                group_col = st.selectbox(
                    "Select Category",
                    categorical_columns,
                    key="group_category"
                )

                value_col = st.selectbox(
                    "Select Numerical Column",
                    analysis_columns,
                    key="group_numeric"
                )

                aggregation = st.selectbox(
                    "Aggregation Method",
                    [
                        "Mean",
                        "Sum",
                        "Count",
                        "Median",
                        "Max",
                        "Min"
                    ]
                )

                grouped_data = numeric_df.copy()

                grouped_data[group_col] = active_df[group_col]

                grouped_data = grouped_data.dropna(
                    subset=[group_col]
                )

                grouped = grouped_data.groupby(
                    group_col,
                    observed=True
                )[value_col]

                if aggregation == "Mean":
                    result = grouped.mean()

                elif aggregation == "Sum":
                    result = grouped.sum()

                elif aggregation == "Count":
                    result = grouped.count()

                elif aggregation == "Median":
                    result = grouped.median()

                elif aggregation == "Max":
                    result = grouped.max()

                else:
                    result = grouped.min()

                result = result.sort_values(
                    ascending=False
                ).head(20)

                st.dataframe(
                    result.reset_index(name=aggregation),
                    use_container_width=True
                )

                st.bar_chart(result)

            else:

                st.info(
                    "Group By requires categorical and numerical columns."
                )

            # Relationship Between Columns

            st.markdown("---")

            st.subheader("Relationship Between Selected Columns")

            if len(analysis_columns) >= 2:

                relationship_col = st.selectbox(
                    "Select First Column",
                    analysis_columns,
                    key="relationship_first"
                )

                relationship_options = [
                    col for col in analysis_columns
                    if col != relationship_col
                ]

                relationship_col2 = st.selectbox(
                    "Select Second Column",
                    relationship_options,
                    key="relationship_second"
                )

                relationship_data = numeric_df[
                    [relationship_col, relationship_col2]
                ].dropna()

                if len(relationship_data) > 1:

                    relationship = relationship_data[
                        relationship_col
                    ].corr(
                        relationship_data[relationship_col2]
                    )

                    st.metric(
                        "Pearson Correlation",
                        f"{relationship:.4f}"
                    )

                    fig = px.scatter(
                        relationship_data,
                        x=relationship_col,
                        y=relationship_col2,
                        title="Relationship Between Selected Columns"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                else:

                    st.warning(
                        "Not enough valid data to analyze this relationship."
                    )

            else:

                st.info("At least two numerical columns are required.")

        # ==================================================
        # 13. VISUALIZATION
        # ==================================================

        elif page == "Visualization":

            st.header("📈 Data Visualization")

            chart_type = st.selectbox(
                "Choose Chart Type",
                [
                    "Histogram",
                    "Bar Chart",
                    "Box Plot",
                    "Scatter Plot",
                    "Line Chart",
                    "Pie Chart",
                    "Correlation Heatmap"
                ]
            )

            fig = None

            if chart_type == "Histogram":

                if analysis_columns:

                    col = st.selectbox(
                        "Select Column",
                        analysis_columns
                    )

                    fig = px.histogram(
                        numeric_df,
                        x=col,
                        title=f"Distribution of {col}"
                    )

                else:

                    st.warning("No numerical columns available.")

            elif chart_type == "Bar Chart":

                if categorical_columns:

                    col = st.selectbox(
                        "Select Column",
                        categorical_columns
                    )

                    counts = (
                        active_df[col]
                        .dropna()
                        .value_counts()
                        .head(15)
                        .reset_index()
                    )

                    counts.columns = [
                        "Category",
                        "Count"
                    ]

                    fig = px.bar(
                        counts,
                        x="Category",
                        y="Count",
                        title=f"Distribution of {col}"
                    )

                else:

                    st.warning("No categorical columns available.")

            elif chart_type == "Pie Chart":

                if categorical_columns:

                    col = st.selectbox(
                        "Select Column",
                        categorical_columns,
                        key="pie_column"
                    )

                    counts = (
                        active_df[col]
                        .dropna()
                        .value_counts()
                        .head(10)
                        .reset_index()
                    )

                    counts.columns = [
                        "Category",
                        "Count"
                    ]

                    fig = px.pie(
                        counts,
                        names="Category",
                        values="Count",
                        title=f"Distribution of {col}"
                    )

                else:

                    st.warning("No categorical columns available.")

            elif chart_type == "Box Plot":

                if analysis_columns:

                    col = st.selectbox(
                        "Select Column",
                        analysis_columns
                    )

                    fig = px.box(
                        numeric_df,
                        y=col,
                        title=f"Box Plot of {col}"
                    )

                else:

                    st.warning("No numerical columns available.")

            elif chart_type in ["Scatter Plot", "Line Chart"]:

                if len(analysis_columns) >= 2:

                    x_col = st.selectbox(
                        "Select X Axis",
                        analysis_columns,
                        key="chart_x"
                    )

                    y_options = [
                        col for col in analysis_columns
                        if col != x_col
                    ]

                    y_col = st.selectbox(
                        "Select Y Axis",
                        y_options,
                        key="chart_y"
                    )

                    if chart_type == "Scatter Plot":

                        fig = px.scatter(
                            numeric_df,
                            x=x_col,
                            y=y_col,
                            title=f"{y_col} vs {x_col}"
                        )

                    else:

                        line_data = numeric_df[
                            [x_col, y_col]
                        ].dropna().sort_values(
                            x_col
                        ).head(500)

                        fig = px.line(
                            line_data,
                            x=x_col,
                            y=y_col,
                            title=f"{y_col} over {x_col}"
                        )

                else:

                    st.warning(
                        "This chart requires at least two numerical columns."
                    )

            elif chart_type == "Correlation Heatmap":

                if len(analysis_columns) >= 2:

                    corr = numeric_df[
                        analysis_columns
                    ].corr()

                    fig = px.imshow(
                        corr,
                        text_auto=True,
                        title="Correlation Heatmap",
                        color_continuous_scale="RdBu_r"
                    )

                else:

                    st.warning(
                        "At least two numerical columns are required."
                    )

            if fig is not None:

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.session_state["current_chart"] = fig

                chart_html = fig.to_html(
                    include_plotlyjs=True
                )

                st.download_button(
                    "Download Chart as HTML",
                    data=chart_html,
                    file_name="data_visualization.html",
                    mime="text/html"
                )

        # ==================================================
        # 14. DATA PREPROCESSING
        # ==================================================

        elif page == "Data Preprocessing":

            st.header("⚙️ Data Preprocessing")

            # Numerical Scaling

            st.subheader("Numerical Scaling")

            if analysis_columns:

                scaling = st.selectbox(
                    "Choose Scaling Method",
                    [
                        "StandardScaler",
                        "MinMaxScaler"
                    ]
                )

                scaling_columns = st.multiselect(
                    "Select Numerical Columns",
                    analysis_columns,
                    default=analysis_columns
                )

                if st.button("Apply Scaling"):

                    if not scaling_columns:

                        st.warning(
                            "Please select at least one numerical column."
                        )

                    else:

                        scaled_df = active_df.copy()

                        scaler = (
                            StandardScaler()
                            if scaling == "StandardScaler"
                            else MinMaxScaler()
                        )

                        values = numeric_df[
                            scaling_columns
                        ].replace(
                            [np.inf, -np.inf],
                            np.nan
                        )

                        medians = values.median()

                        values = values.fillna(medians)

                        valid_columns = [
                            col for col in scaling_columns
                            if values[col].notna().any()
                        ]

                        if valid_columns:

                            scaled_df[valid_columns] = (
                                scaler.fit_transform(
                                    values[valid_columns]
                                )
                            )

                            st.session_state["scaled_df"] = (
                                scaled_df.copy()
                            )

                            st.success(
                                f"{scaling} applied successfully!"
                            )

                            st.dataframe(
                                scaled_df.head(10),
                                use_container_width=True
                            )

                        else:

                            st.warning(
                                "Selected columns do not contain valid numeric values."
                            )

            else:

                st.warning("No numerical columns available.")

            # Categorical Encoding

            st.markdown("---")

            st.subheader("Categorical Encoding")

            if categorical_columns:

                encoding_method = st.selectbox(
                    "Choose Encoding Method",
                    [
                        "Label Encoding",
                        "One-Hot Encoding"
                    ]
                )

                encoding_columns = st.multiselect(
                    "Select Categorical Columns",
                    categorical_columns
                )

                if st.button("Apply Encoding"):

                    if not encoding_columns:

                        st.warning(
                            "Please select categorical columns."
                        )

                    else:

                        encoded_df = active_df.copy()

                        if encoding_method == "Label Encoding":

                            for col in encoding_columns:

                                values = (
                                    encoded_df[col]
                                    .astype("string")
                                    .fillna("Missing")
                                )

                                encoder = LabelEncoder()

                                encoded_df[col] = (
                                    encoder.fit_transform(values)
                                )

                        else:

                            encoded_df = pd.get_dummies(
                                encoded_df,
                                columns=encoding_columns,
                                dummy_na=True,
                                dtype=int
                            )

                        st.session_state["encoded_df"] = (
                            encoded_df.copy()
                        )

                        st.success(
                            f"{encoding_method} applied successfully!"
                        )

                        st.dataframe(
                            encoded_df.head(10),
                            use_container_width=True
                        )

            else:

                st.info("No categorical columns available.")

        # ==================================================
        # 15. EXPORT & DOWNLOAD
        # ==================================================

        elif page == "Export & Download":

            st.header("📥 Export & Download")

            export_option = st.selectbox(
                "Choose Dataset to Export",
                [
                    "Original Dataset",
                    "Cleaned Dataset",
                    "Scaled Dataset",
                    "Encoded Dataset"
                ]
            )

            if export_option == "Cleaned Dataset":

                export_df = st.session_state.get(
                    "cleaned_df",
                    original_df
                ).copy()

            elif export_option == "Scaled Dataset":

                export_df = st.session_state.get(
                    "scaled_df",
                    active_df
                ).copy()

            elif export_option == "Encoded Dataset":

                export_df = st.session_state.get(
                    "encoded_df",
                    active_df
                ).copy()

            else:

                export_df = original_df.copy()

            st.write(
                f"Rows available for export: {len(export_df):,}"
            )

            st.write(
                f"Columns available for export: {len(export_df.columns):,}"
            )

            st.dataframe(
                export_df.head(10),
                use_container_width=True
            )

            col1, col2 = st.columns(2)

            with col1:

                st.download_button(
                    label="Download CSV",
                    data=get_csv_bytes(export_df),
                    file_name="stack_overflow_export.csv",
                    mime="text/csv"
                )

            with col2:

                st.download_button(
                    label="Download Excel",
                    data=get_excel_bytes(export_df),
                    file_name="stack_overflow_export.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            # DATA QUALITY REPORT

            st.markdown("---")

            st.subheader("📋 Data Quality Report")

            report_numeric_columns = []

            for col in export_df.columns:

                if pd.api.types.is_numeric_dtype(export_df[col]):

                    report_numeric_columns.append(col)
                    continue

                converted = pd.to_numeric(
                    export_df[col],
                    errors="coerce"
                )

                valid_values = export_df[col].notna().sum()

                if valid_values > 0:

                    conversion_ratio = (
                        converted.notna().sum() / valid_values
                    )

                    if conversion_ratio >= 0.80:

                        report_numeric_columns.append(col)

            report_categorical_columns = [
                col for col in export_df.columns
                if col not in report_numeric_columns
            ]

            quality_report = pd.DataFrame({

                "Metric": [
                    "Total Rows",
                    "Total Columns",
                    "Missing Values",
                    "Duplicate Rows",
                    "Numerical Columns",
                    "Categorical Columns"
                ],

                "Value": [

                    len(export_df),

                    len(export_df.columns),

                    int(
                        export_df.isnull().sum().sum()
                    ),

                    int(
                        export_df.duplicated().sum()
                    ),

                    len(report_numeric_columns),

                    len(report_categorical_columns)

                ]

            })

            st.dataframe(
                quality_report,
                use_container_width=True
            )

            st.download_button(
                "Download Data Quality Report",
                data=get_csv_bytes(quality_report),
                file_name="data_quality_report.csv",
                mime="text/csv"
            )

    except Exception as e:

        st.error(
            f"Error processing dataset: {e}"
        )

else:

    st.info(
        "Please upload a CSV or Excel dataset to get started."
    )
