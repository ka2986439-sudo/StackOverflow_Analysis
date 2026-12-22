
import streamlit as st
import pandas as pd
import plotly.express as px


def show_eda(numeric_df, analysis_columns, categorical_columns, active_df):

    st.header("📊 Exploratory Data Analysis")

    st.write(
        "Explore statistical summaries, distributions, "
        "correlations and relationships between variables."
    )

    # 1. Numerical Column Analysis
    st.subheader("Numerical Column Analysis")

    if analysis_columns:

        selected_column = st.selectbox(
            "Select Numerical Column",
            analysis_columns,
            key="eda_numerical_column"
        )

        if selected_column in numeric_df.columns:

            column_data = numeric_df[selected_column].dropna()

            if not column_data.empty:

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Mean",
                    f"{column_data.mean():,.2f}"
                )

                col2.metric(
                    "Median",
                    f"{column_data.median():,.2f}"
                )

                col3.metric(
                    "Standard Deviation",
                    f"{column_data.std():,.2f}"
                )

                st.subheader("Statistical Summary")

                st.dataframe(
                    column_data.describe().to_frame(),
                    use_container_width=True
                )

                col4, col5, col6 = st.columns(3)

                mode_values = column_data.mode()

                mode_value = (
                    mode_values.iloc[0]
                    if not mode_values.empty
                    else "N/A"
                )

                col4.metric("Mode", str(mode_value))
                col5.metric("Minimum", f"{column_data.min():,.2f}")
                col6.metric("Maximum", f"{column_data.max():,.2f}")

            else:
                st.warning("No valid numerical values in this column.")

    else:
        st.warning("No numerical columns available for analysis.")

    st.divider()

    # 2. Correlation Analysis
    st.subheader("Correlation Analysis")

    available_numeric = [
        col for col in analysis_columns
        if col in numeric_df.columns
        and numeric_df[col].notna().sum() > 1
    ]

    if len(available_numeric) >= 2:

        correlation_matrix = numeric_df[
            available_numeric
        ].corr()

        st.dataframe(
            correlation_matrix,
            use_container_width=True
        )

    else:
        st.info(
            "At least two numerical columns are required "
            "for correlation analysis."
        )

    st.divider()

    # 3. Frequency Distribution
    st.subheader("Frequency Distribution")

    if categorical_columns:

        selected_category = st.selectbox(
            "Select Categorical Column",
            categorical_columns,
            key="eda_frequency_column"
        )

        frequency_data = (
            active_df[selected_category]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(20)
            .reset_index()
        )

        frequency_data.columns = [
            selected_category,
            "Count"
        ]

        st.dataframe(
            frequency_data,
            use_container_width=True
        )

        fig = px.bar(
            frequency_data,
            x=selected_category,
            y="Count",
            title=f"Frequency Distribution of {selected_category}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No categorical columns available.")

    st.divider()

    # 4. Group By and Aggregation
    st.subheader("Group By and Aggregation")

    if categorical_columns and analysis_columns:

        group_column = st.selectbox(
            "Select Grouping Column",
            categorical_columns,
            key="eda_group_column"
        )

        aggregation_column = st.selectbox(
            "Select Numerical Column",
            analysis_columns,
            key="eda_aggregation_column"
        )

        aggregation_method = st.selectbox(
            "Select Aggregation Method",
            ["Mean", "Sum", "Median", "Minimum", "Maximum", "Count"],
            key="eda_aggregation_method"
        )

        aggregation_functions = {
            "Mean": "mean",
            "Sum": "sum",
            "Median": "median",
            "Minimum": "min",
            "Maximum": "max",
            "Count": "count"
        }

        temp_df = active_df[
            [group_column, aggregation_column]
        ].copy()

        temp_df[aggregation_column] = pd.to_numeric(
            temp_df[aggregation_column],
            errors="coerce"
        )

        grouped_data = (
            temp_df
            .groupby(group_column, dropna=False)[aggregation_column]
            .agg(aggregation_functions[aggregation_method])
            .reset_index()
        )

        grouped_data = grouped_data.sort_values(
            by=aggregation_column,
            ascending=False
        )

        st.dataframe(
            grouped_data,
            use_container_width=True
        )

        fig = px.bar(
            grouped_data.head(20),
            x=group_column,
            y=aggregation_column,
            title=f"{aggregation_method} of {aggregation_column} by {group_column}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info(
            "Group By requires at least one categorical "
            "and one numerical column."
        )

    st.divider()

    # 5. Relationship Between Selected Columns
    st.subheader("Relationship Between Selected Columns")

    if len(available_numeric) >= 2:

        col1, col2 = st.columns(2)

        with col1:
            x_column = st.selectbox(
                "Select X-Axis",
                available_numeric,
                key="eda_x_column"
            )

        with col2:
            y_options = [
                col for col in available_numeric
                if col != x_column
            ]

            y_column = st.selectbox(
                "Select Y-Axis",
                y_options,
                key="eda_y_column"
            )

        relationship_df = numeric_df[
            [x_column, y_column]
        ].dropna()

        if not relationship_df.empty:

            correlation = relationship_df[
                x_column
            ].corr(relationship_df[y_column])

            st.metric(
                "Pearson Correlation",
                f"{correlation:.4f}"
            )

            fig = px.scatter(
                relationship_df,
                x=x_column,
                y=y_column,
                title=f"{x_column} vs {y_column}",
                opacity=0.6
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.warning("No valid data available for this relationship.")

    else:
        st.info(
            "At least two numerical columns are required "
            "to explore relationships."
        )
