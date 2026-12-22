

import streamlit as st
import pandas as pd

from modules.data_utils import (
    get_csv_bytes,
    get_excel_bytes
)

from modules.pdf_report import get_pdf_report_bytes


def show_export(original_df, active_df):

    st.header("📥 Export & Download")

    st.write(
        "Export your datasets in different formats "
        "and generate an automated data quality report."
    )

    # ==============================================
    # 1. SELECT DATASET
    # ==============================================

    st.subheader("Select Dataset to Export")

    dataset_option = st.selectbox(
        "Choose Dataset",
        [
            "Original Dataset",
            "Cleaned Dataset",
            "Scaled Dataset",
            "Encoded Dataset"
        ],
        key="export_dataset_option"
    )

    if dataset_option == "Original Dataset":

        export_df = original_df.copy()

    elif dataset_option == "Cleaned Dataset":

        export_df = st.session_state.get(
            "cleaned_df",
            active_df
        ).copy()

    elif dataset_option == "Scaled Dataset":

        export_df = st.session_state.get(
            "scaled_df",
            active_df
        ).copy()

    else:

        export_df = st.session_state.get(
            "encoded_df",
            active_df
        ).copy()

    st.write("Selected Dataset Preview")

    st.dataframe(
        export_df.head(20),
        use_container_width=True
    )

    st.metric(
        "Rows Available for Export",
        f"{len(export_df):,}"
    )

    # ==============================================
    # 2. CSV EXPORT
    # ==============================================

    st.subheader("CSV Export")

    st.download_button(
        label="⬇️ Download CSV",
        data=get_csv_bytes(export_df),
        file_name="exported_dataset.csv",
        mime="text/csv"
    )

    # ==============================================
    # 3. EXCEL EXPORT
    # ==============================================

    st.subheader("Excel Export")

    st.download_button(
        label="⬇️ Download Excel",
        data=get_excel_bytes(export_df),
        file_name="exported_dataset.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.divider()

    # ==============================================
    # 4. DATA QUALITY REPORT
    # ==============================================

    st.subheader("Data Quality Report")

    quality_report = pd.DataFrame({
        "Column": export_df.columns,
        "Data Type": [
            str(export_df[col].dtype)
            for col in export_df.columns
        ],
        "Missing Values": [
            int(export_df[col].isnull().sum())
            for col in export_df.columns
        ],
        "Missing Percentage": [
            round(
                export_df[col].isnull().mean() * 100,
                2
            )
            for col in export_df.columns
        ],
        "Unique Values": [
            int(export_df[col].nunique())
            for col in export_df.columns
        ]
    })

    st.dataframe(
        quality_report,
        use_container_width=True
    )

    st.download_button(
        label="⬇️ Download Data Quality Report CSV",
        data=get_csv_bytes(quality_report),
        file_name="data_quality_report.csv",
        mime="text/csv"
    )

    st.divider()

    # ==============================================
    # 5. PDF REPORT GENERATION
    # ==============================================

    st.subheader("📄 PDF Report Generation")

    st.write(
        "Generate a professional PDF report containing "
        "dataset overview, data quality, numerical statistics "
        "and categorical summary."
    )

    try:

        pdf_bytes = get_pdf_report_bytes(export_df)

        st.download_button(
            label="⬇️ Download PDF Report",
            data=pdf_bytes,
            file_name="automated_data_analysis_report.pdf",
            mime="application/pdf"
        )

        st.success("PDF report generated successfully!")

    except Exception as error:

        st.error(
            f"PDF report generation failed: {error}"
        )
