
import streamlit as st
import pandas as pd

from modules.data_utils import get_csv_bytes


def show_data_explorer(active_df, detected_numeric_columns):

    st.header("🔍 Data Explorer")

    st.write(
        "Explore your dataset, apply interactive filters, "
        "and analyze the filtered data."
    )

    # Categorical Filters

    st.markdown("---")
    st.subheader("🎯 Advanced Interactive Filtering")

    filtered_df = active_df.copy()

    filter_numeric_columns = detected_numeric_columns.copy()

    filter_categorical_columns = [
        col for col in active_df.columns
        if col not in filter_numeric_columns
    ]

    st.markdown("### 🏷️ Categorical Filters")

    if filter_categorical_columns:

        selected_categorical_columns = st.multiselect(
            "Select Categorical Columns to Filter",
            filter_categorical_columns,
            key="advanced_categorical_columns"
        )

        for col in selected_categorical_columns:

            unique_values = (
                active_df[col]
                .dropna()
                .unique()
                .tolist()
            )

            selected_values = st.multiselect(
                f"Select values for {col}",
                options=unique_values,
                default=unique_values,
                key=f"filter_values_{col}"
            )

            include_missing = st.checkbox(
                f"Include missing values in {col}",
                value=True,
                key=f"filter_missing_{col}"
            )

            if selected_values:
                column_mask = active_df[col].isin(selected_values)
            else:
                column_mask = pd.Series(
                    False,
                    index=active_df.index
                )

            if include_missing:
                column_mask = (
                    column_mask | active_df[col].isna()
                )

            filtered_df = filtered_df.loc[
                column_mask.reindex(
                    filtered_df.index,
                    fill_value=False
                )
            ]

    else:
        st.info(
            "No categorical columns are available for filtering."
        )

    # Numerical Filters

    st.markdown("---")
    st.markdown("### 🔢 Numerical Filters")

    if filter_numeric_columns:

        selected_numeric_columns = st.multiselect(
            "Select Numerical Columns to Filter",
            filter_numeric_columns,
            key="advanced_numeric_columns"
        )

        for col in selected_numeric_columns:

            numeric_values = pd.to_numeric(
                active_df[col],
                errors="coerce"
            )

            valid_values = numeric_values.dropna()

            if valid_values.empty:
                st.warning(
                    f"No valid numerical values found in {col}."
                )
                continue

            min_value = float(valid_values.min())
            max_value = float(valid_values.max())

            if min_value == max_value:
                st.info(
                    f"{col} contains only one numerical value: "
                    f"{min_value}."
                )
                continue

            selected_range = st.slider(
                f"Select range for {col}",
                min_value=min_value,
                max_value=max_value,
                value=(min_value, max_value),
                key=f"numeric_range_{col}"
            )

            numeric_mask = numeric_values.between(
                selected_range[0],
                selected_range[1]
            )

            filtered_df = filtered_df.loc[
                numeric_mask.reindex(
                    filtered_df.index,
                    fill_value=False
                )
            ]

    else:
        st.info(
            "No numerical columns are available for filtering."
        )

    # Filtering Results

    st.markdown("---")
    st.subheader("📊 Filtering Results")

    original_rows = len(active_df)
    filtered_rows = len(filtered_df)
    removed_rows = original_rows - filtered_rows

    col1, col2, col3 = st.columns(3)

    col1.metric("Original Rows", f"{original_rows:,}")
    col2.metric("Filtered Rows", f"{filtered_rows:,}")
    col3.metric("Removed Rows", f"{removed_rows:,}")

    if filtered_df.empty:
        st.warning(
            "No rows match the selected filters. "
            "Please change your filter selections."
        )
    else:
        st.success("Filters applied successfully!")

        st.download_button(
            label="📥 Download Filtered Dataset",
            data=get_csv_bytes(filtered_df),
            file_name="filtered_dataset.csv",
            mime="text/csv",
            key="download_filtered_dataset"
        )

    # Filtered Dataset Preview

    st.markdown("---")
    st.subheader("📋 Filtered Dataset Preview")

    st.caption("First 20 rows after filtering")

    st.dataframe(
        filtered_df.head(20),
        use_container_width=True
    )

    st.subheader("Last 20 Rows")

    st.dataframe(
        filtered_df.tail(20),
        use_container_width=True
    )

    # Column Information

    st.markdown("---")
    st.subheader("📌 Column Information")

    column_info = pd.DataFrame({

        "Column": filtered_df.columns,

        "Original Data Type":
            filtered_df.dtypes.astype(str).values,

        "Detected Type": [
            "Numerical"
            if c in detected_numeric_columns
            else "Categorical"
            for c in filtered_df.columns
        ],

        "Missing Values":
            filtered_df.isnull().sum().values,

        "Missing Percentage": (
            filtered_df.isnull().mean().values * 100
        ).round(2),

        "Unique Values":
            filtered_df.nunique().values

    })

    st.dataframe(
        column_info,
        use_container_width=True
    )

    # Descriptive Statistics

    st.markdown("---")
    st.subheader("📈 Descriptive Statistics")

    filtered_numeric_columns = [
        col for col in detected_numeric_columns
        if col in filtered_df.columns
    ]

    if filtered_numeric_columns:

        filtered_numeric_df = filtered_df[
            filtered_numeric_columns
        ].copy()

        for col in filtered_numeric_columns:

            filtered_numeric_df[col] = pd.to_numeric(
                filtered_numeric_df[col],
                errors="coerce"
            )

        stats = filtered_numeric_df.describe().transpose()

        st.dataframe(
            stats,
            use_container_width=True
        )

    else:
        st.info(
            "No numerical columns found in the filtered dataset."
        )

    # Categorical Statistics

    st.markdown("---")
    st.subheader("🏷️ Categorical Statistics")

    filtered_categorical_columns = [
        col for col in filtered_df.columns
        if col not in detected_numeric_columns
    ]

    if filtered_categorical_columns and not filtered_df.empty:

        categorical_stats = (
            filtered_df[filtered_categorical_columns]
            .describe()
            .transpose()
        )

        st.dataframe(
            categorical_stats,
            use_container_width=True
        )

    else:
        st.info(
            "No categorical statistics available."
        )

    # Summary

    st.markdown("---")
    st.subheader("📊 Dataset Summary After Filtering")

    summary_col1, summary_col2, summary_col3 = st.columns(3)

    summary_col1.metric(
        "Total Columns",
        len(filtered_df.columns)
    )

    summary_col2.metric(
        "Missing Values",
        f"{filtered_df.isnull().sum().sum():,}"
    )

    summary_col3.metric(
        "Duplicate Rows",
        f"{filtered_df.duplicated().sum():,}"
    )
