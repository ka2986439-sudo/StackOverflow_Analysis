
import streamlit as st
import pandas as pd


def show_data_cleaning(current_df, analysis_columns, original_df):

    st.header("🧹 Data Cleaning")

    st.write(
        "Clean missing values, duplicates, data types and outliers."
    )

    st.info(
        "Cleaning operations are saved automatically "
        "and preserved between operations."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Current Rows", f"{len(current_df):,}")
    col2.metric(
        "Missing Values",
        f"{current_df.isnull().sum().sum():,}"
    )
    col3.metric(
        "Duplicate Rows",
        f"{current_df.duplicated().sum():,}"
    )

    st.markdown("---")
    st.subheader("Missing Values Analysis")

    missing_info = pd.DataFrame({
        "Column": current_df.columns,
        "Missing Values": current_df.isnull().sum().values,
        "Missing Percentage": (
            current_df.isnull().mean().values * 100
        ).round(2)
    })

    st.dataframe(missing_info, use_container_width=True)

    st.markdown("---")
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
    st.subheader("Duplicate Rows")

    detected_duplicates = int(current_df.duplicated().sum())

    st.write(
        f"Detected Duplicate Rows: {detected_duplicates:,}"
    )

    remove_duplicates = st.checkbox(
        "Remove Duplicate Rows",
        key="clean_remove_duplicates"
    )

    st.markdown("---")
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
    st.subheader("Outlier Detection (IQR)")

    available_outlier_columns = [
        col for col in analysis_columns
        if col in current_df.columns
    ]

    outlier_columns = st.multiselect(
        "Select Numerical Columns to Check",
        available_outlier_columns,
        key="clean_outlier_columns"
    )

    remove_outliers = st.checkbox(
        "Remove Rows Containing Selected Outliers",
        key="clean_remove_outliers"
    )

    st.markdown("---")

    if st.button("Apply Cleaning", type="primary"):

        cleaned_df = st.session_state["cleaned_df"].copy()
        rows_before_cleaning = len(cleaned_df)

        conversion_errors = 0
        conversion_message = None

        # Data Type Conversion

        if convert_data_type and target_type != "No Conversion":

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

        # Missing Values Handling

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

                    ratio = values.notna().sum() / valid_count

                    is_numeric = (
                        ratio >= 0.80
                        or pd.api.types.is_numeric_dtype(cleaned_df[col])
                    )

                    if is_numeric:

                        if strategy == "Fill Numerical with Mean":
                            fill_value = values.mean()
                        else:
                            fill_value = values.median()

                        if pd.notna(fill_value):
                            cleaned_df[col] = values.fillna(fill_value)

        elif strategy == "Fill Missing Values with Mode":

            for col in cleaned_df.columns:

                mode_values = cleaned_df[col].mode(dropna=True)

                if not mode_values.empty:

                    cleaned_df[col] = cleaned_df[col].fillna(
                        mode_values.iloc[0]
                    )

        # Remove Duplicates

        if remove_duplicates:
            cleaned_df = cleaned_df.drop_duplicates().copy()

        # IQR Outlier Detection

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

                count = int(column_outliers.sum())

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

        # Save Cleaned Dataset

        st.session_state["cleaned_df"] = cleaned_df.copy()

        st.session_state.pop("scaled_df", None)
        st.session_state.pop("encoded_df", None)

        st.success("Cleaning operation completed!")

        if conversion_message:
            st.success(conversion_message)

        elif target_type == "No Conversion":
            st.info("No data type conversion was performed.")

        # Display Results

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

        updated_types.columns = ["Column", "Data Type"]

        st.dataframe(
            updated_types,
            use_container_width=True
        )

    # Reset Cleaning

    st.markdown("---")
    st.subheader("Reset Cleaning")

    if st.button("Restore Original Dataset"):

        st.session_state["cleaned_df"] = original_df.copy()

        st.session_state.pop("scaled_df", None)
        st.session_state.pop("encoded_df", None)

        st.success(
            "Original dataset restored successfully!"
        )

        st.rerun()
