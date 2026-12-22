
import streamlit as st
import plotly.express as px


def show_dashboard(
    active_df,
    total_rows,
    total_columns,
    missing_values,
    duplicate_rows,
    detected_numeric_columns,
    categorical_columns
):

    st.header("📈 Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Rows", f"{total_rows:,}")
    col2.metric("Total Columns", f"{total_columns:,}")
    col3.metric("Missing Values", f"{missing_values:,}")
    col4.metric("Duplicate Rows", f"{duplicate_rows:,}")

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
        st.write(f"Numerical: {len(detected_numeric_columns)}")
        st.write(f"Categorical: {len(categorical_columns)}")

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

        country_counts.columns = ["Country", "Responses"]

        fig = px.bar(
            country_counts,
            x="Country",
            y="Responses",
            title="Top 10 Countries by Responses"
        )

        st.plotly_chart(fig, use_container_width=True)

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

        role_counts.columns = ["Role", "Responses"]

        fig = px.pie(
            role_counts,
            names="Role",
            values="Responses",
            title="Professional Roles"
        )

        st.plotly_chart(fig, use_container_width=True)
