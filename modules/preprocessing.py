
import streamlit as st
import pandas as pd
import numpy as np

from sklearn.preprocessing import (
    StandardScaler,
    MinMaxScaler,
    LabelEncoder
)


def show_preprocessing(
    active_df,
    numeric_df,
    analysis_columns,
    categorical_columns
):

    st.header("⚙️ Data Preprocessing")

    st.write(
        "Prepare your dataset using missing data handling, "
        "numerical scaling and categorical encoding techniques."
    )

    # ==============================================
    # 1. MISSING DATA HANDLING
    # ==============================================

    st.subheader("Missing Data Handling")

    missing_count = active_df.isnull().sum()
    missing_percentage = (
        missing_count / len(active_df) * 100
        if len(active_df) > 0
        else missing_count
    )

    missing_report = pd.DataFrame({
        "Missing Values": missing_count,
        "Missing Percentage (%)": missing_percentage.round(2)
    })

    missing_report = missing_report[
        missing_report["Missing Values"] > 0
    ]

    total_missing = int(active_df.isnull().sum().sum())

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Missing Values",
        f"{total_missing:,}"
    )

    col2.metric(
        "Columns With Missing Values",
        len(missing_report)
    )

    if not missing_report.empty:

        st.write("Missing Values Report")

        st.dataframe(
            missing_report,
            use_container_width=True
        )

        missing_columns = missing_report.index.tolist()

        selected_missing_columns = st.multiselect(
            "Select Columns to Handle Missing Values",
            missing_columns,
            default=missing_columns,
            key="preprocessing_missing_columns"
        )

        missing_method = st.selectbox(
            "Select Missing Data Handling Method",
            [
                "Mean Imputation",
                "Median Imputation",
                "Mode Imputation",
                "Drop Rows"
            ],
            key="preprocessing_missing_method"
        )

        if st.button(
            "Apply Missing Data Handling",
            key="apply_missing_handling"
        ):

            if not selected_missing_columns:

                st.warning(
                    "Please select at least one column."
                )

            else:

                cleaned_df = active_df.copy()

                if missing_method == "Drop Rows":

                    cleaned_df = cleaned_df.dropna(
                        subset=selected_missing_columns
                    )

                elif missing_method == "Mean Imputation":

                    for column in selected_missing_columns:

                        numeric_values = pd.to_numeric(
                            cleaned_df[column],
                            errors="coerce"
                        )

                        if numeric_values.notna().any():

                            cleaned_df[column] = (
                                numeric_values.fillna(
                                    numeric_values.mean()
                                )
                            )

                        else:

                            st.warning(
                                f"{column} is not suitable for Mean. "
                                "Use Mode instead."
                            )

                elif missing_method == "Median Imputation":

                    for column in selected_missing_columns:

                        numeric_values = pd.to_numeric(
                            cleaned_df[column],
                            errors="coerce"
                        )

                        if numeric_values.notna().any():

                            cleaned_df[column] = (
                                numeric_values.fillna(
                                    numeric_values.median()
                                )
                            )

                        else:

                            st.warning(
                                f"{column} is not suitable for Median. "
                                "Use Mode instead."
                            )

                elif missing_method == "Mode Imputation":

                    for column in selected_missing_columns:

                        modes = cleaned_df[column].mode(
                            dropna=True
                        )

                        if not modes.empty:

                            cleaned_df[column] = (
                                cleaned_df[column].fillna(
                                    modes.iloc[0]
                                )
                            )

                remaining_missing = int(
                    cleaned_df.isnull().sum().sum()
                )

                st.session_state["preprocessed_missing_df"] = (
                    cleaned_df
                )

                st.success(
                    "Missing data handling applied successfully!"
                )

                result_col1, result_col2, result_col3 = st.columns(3)

                result_col1.metric(
                    "Rows Before",
                    f"{len(active_df):,}"
                )

                result_col2.metric(
                    "Rows After",
                    f"{len(cleaned_df):,}"
                )

                result_col3.metric(
                    "Remaining Missing Values",
                    f"{remaining_missing:,}"
                )

        if "preprocessed_missing_df" in st.session_state:

            st.write("Processed Dataset Preview")

            st.dataframe(
                st.session_state["preprocessed_missing_df"].head(20),
                use_container_width=True
            )

    else:

        st.success(
            "Great! No missing values were found in this dataset."
        )

    st.divider()

    # ==============================================
    # 2. NUMERICAL SCALING
    # ==============================================

    st.subheader("Numerical Scaling")

    if analysis_columns:

        scaling_method = st.selectbox(
            "Select Scaling Method",
            [
                "StandardScaler",
                "MinMaxScaler"
            ],
            key="preprocessing_scaling_method"
        )

        selected_numeric_columns = st.multiselect(
            "Select Numerical Columns",
            analysis_columns,
            default=analysis_columns[:min(3, len(analysis_columns))],
            key="preprocessing_numeric_columns"
        )

        if st.button(
            "Apply Scaling",
            key="apply_scaling"
        ):

            if selected_numeric_columns:

                scaler = (
                    StandardScaler()
                    if scaling_method == "StandardScaler"
                    else MinMaxScaler()
                )

                scaled_df = active_df.copy()

                values = (
                    scaled_df[selected_numeric_columns]
                    .apply(pd.to_numeric, errors="coerce")
                    .replace([np.inf, -np.inf], np.nan)
                )

                values = values.fillna(values.median())
                values = values.fillna(0)

                scaled_values = scaler.fit_transform(values)

                scaled_df[selected_numeric_columns] = scaled_values

                st.session_state["scaled_df"] = scaled_df

                st.success(
                    f"{scaling_method} applied successfully!"
                )

            else:

                st.warning(
                    "Please select at least one numerical column."
                )

        if "scaled_df" in st.session_state:

            st.write("Scaled Dataset Preview")

            st.dataframe(
                st.session_state["scaled_df"].head(20),
                use_container_width=True
            )

    else:

        st.info("No numerical columns available for scaling.")

    st.divider()

    # ==============================================
    # 3. CATEGORICAL ENCODING
    # ==============================================

    st.subheader("Categorical Encoding")

    if categorical_columns:

        encoding_method = st.selectbox(
            "Select Encoding Method",
            [
                "Label Encoding",
                "One-Hot Encoding"
            ],
            key="preprocessing_encoding_method"
        )

        selected_categorical_columns = st.multiselect(
            "Select Categorical Columns",
            categorical_columns,
            default=categorical_columns[:min(3, len(categorical_columns))],
            key="preprocessing_categorical_columns"
        )

        if st.button(
            "Apply Encoding",
            key="apply_encoding"
        ):

            if selected_categorical_columns:

                encoded_df = active_df.copy()

                if encoding_method == "Label Encoding":

                    for column in selected_categorical_columns:

                        encoder = LabelEncoder()

                        encoded_df[column] = (
                            encoded_df[column]
                            .fillna("Missing")
                            .astype(str)
                        )

                        encoded_df[column] = encoder.fit_transform(
                            encoded_df[column]
                        )

                else:

                    encoded_df = pd.get_dummies(
                        encoded_df,
                        columns=selected_categorical_columns,
                        dummy_na=True,
                        dtype=int
                    )

                st.session_state["encoded_df"] = encoded_df

                st.success(
                    f"{encoding_method} applied successfully!"
                )

            else:

                st.warning(
                    "Please select at least one categorical column."
                )

        if "encoded_df" in st.session_state:

            st.write("Encoded Dataset Preview")

            st.dataframe(
                st.session_state["encoded_df"].head(20),
                use_container_width=True
            )

    else:

        st.info("No categorical columns available for encoding.")
