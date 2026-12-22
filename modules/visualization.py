
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


def show_visualization(
    numeric_df,
    analysis_columns,
    categorical_columns,
    active_df
):

    st.header("📈 Data Visualization")

    st.write(
        "Create interactive charts to explore patterns, "
        "distributions and relationships in your dataset."
    )

    chart_type = st.selectbox(
        "Select Chart Type",
        [
            "Histogram",
            "Bar Chart",
            "Box Plot",
            "Scatter Plot",
            "Line Chart",
            "Pie Chart",
            "Correlation Heatmap"
        ],
        key="visualization_chart_type"
    )

    fig = None

    # 1. Histogram
    if chart_type == "Histogram":

        if analysis_columns:

            column = st.selectbox(
                "Select Numerical Column",
                analysis_columns,
                key="histogram_column"
            )

            fig = px.histogram(
                numeric_df,
                x=column,
                title=f"Distribution of {column}",
                nbins=30
            )

        else:
            st.warning("No numerical columns available.")

    # 2. Bar Chart
    elif chart_type == "Bar Chart":

        if categorical_columns:

            column = st.selectbox(
                "Select Categorical Column",
                categorical_columns,
                key="bar_column"
            )

            chart_data = (
                active_df[column]
                .fillna("Missing")
                .astype(str)
                .value_counts()
                .head(20)
                .reset_index()
            )

            chart_data.columns = [column, "Count"]

            fig = px.bar(
                chart_data,
                x=column,
                y="Count",
                title=f"Top Categories in {column}"
            )

        else:
            st.warning("No categorical columns available.")

    # 3. Box Plot
    elif chart_type == "Box Plot":

        if analysis_columns:

            column = st.selectbox(
                "Select Numerical Column",
                analysis_columns,
                key="box_column"
            )

            fig = px.box(
                numeric_df,
                y=column,
                title=f"Box Plot of {column}"
            )

        else:
            st.warning("No numerical columns available.")

    # 4. Scatter Plot
    elif chart_type == "Scatter Plot":

        if len(analysis_columns) >= 2:

            col1, col2 = st.columns(2)

            with col1:
                x_column = st.selectbox(
                    "Select X-Axis",
                    analysis_columns,
                    key="scatter_x"
                )

            with col2:

                y_options = [
                    col for col in analysis_columns
                    if col != x_column
                ]

                y_column = st.selectbox(
                    "Select Y-Axis",
                    y_options,
                    key="scatter_y"
                )

            scatter_data = numeric_df[
                [x_column, y_column]
            ].replace([np.inf, -np.inf], np.nan).dropna()

            fig = px.scatter(
                scatter_data,
                x=x_column,
                y=y_column,
                title=f"{x_column} vs {y_column}",
                opacity=0.6
            )

        else:
            st.warning(
                "At least two numerical columns are required."
            )

    # 5. Line Chart
    elif chart_type == "Line Chart":

        if analysis_columns:

            column = st.selectbox(
                "Select Numerical Column",
                analysis_columns,
                key="line_column"
            )

            fig = px.line(
                numeric_df,
                y=column,
                title=f"Line Chart of {column}"
            )

        else:
            st.warning("No numerical columns available.")

    # 6. Pie Chart
    elif chart_type == "Pie Chart":

        if categorical_columns:

            column = st.selectbox(
                "Select Categorical Column",
                categorical_columns,
                key="pie_column"
            )

            pie_data = (
                active_df[column]
                .fillna("Missing")
                .astype(str)
                .value_counts()
                .head(10)
                .reset_index()
            )

            pie_data.columns = [column, "Count"]

            fig = px.pie(
                pie_data,
                names=column,
                values="Count",
                title=f"Distribution of {column}"
            )

        else:
            st.warning("No categorical columns available.")

    # 7. Correlation Heatmap
    elif chart_type == "Correlation Heatmap":

        available_columns = [
            col for col in analysis_columns
            if col in numeric_df.columns
            and numeric_df[col].notna().sum() > 1
        ]

        if len(available_columns) >= 2:

            correlation = numeric_df[
                available_columns
            ].corr()

            fig = px.imshow(
                correlation,
                text_auto=".2f",
                aspect="auto",
                color_continuous_scale="RdBu_r",
                title="Correlation Heatmap"
            )

        else:
            st.warning(
                "At least two numerical columns are required."
            )

    # Display Chart
    if fig is not None:

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.session_state["current_chart"] = fig

        chart_html = fig.to_html(
            include_plotlyjs="cdn"
        )

        st.download_button(
            label="⬇️ Download Chart as HTML",
            data=chart_html,
            file_name="visualization_chart.html",
            mime="text/html"
        )
