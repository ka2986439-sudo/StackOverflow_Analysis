
import io
import re
import numpy as np
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def detect_numeric_columns(data):
    """
    Detect native numeric columns and numeric values stored as text.
    The original dataset is not modified.
    """

    numeric_data = pd.DataFrame(index=data.index)

    for col in data.columns:

        # IDs are identifiers, not numerical measurements
        if re.search(r'id$', str(col), re.IGNORECASE):
            continue

        if pd.api.types.is_numeric_dtype(data[col]):

            numeric_data[col] = pd.to_numeric(
                data[col],
                errors="coerce"
            )
            continue

        # Try converting text columns into numbers
        cleaned = (
            data[col]
            .astype("string")
            .str.replace(",", "", regex=False)
            .str.strip()
        )

        converted = pd.to_numeric(
            cleaned,
            errors="coerce"
        )

        non_missing = data[col].notna().sum()

        if non_missing == 0:
            continue

        conversion_ratio = (
            converted.notna().sum() / non_missing
        )

        # At least 80% of non-missing values must be numeric
        if conversion_ratio >= 0.80:

            numeric_data[col] = converted

    return numeric_data


def get_pdf_report_bytes(data):

    output = io.BytesIO()

    doc = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#1E3A8A"),
        alignment=TA_CENTER,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#1D4ED8"),
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    elements = []

    # Detect numerical columns correctly
    numeric_data = detect_numeric_columns(data)

    categorical_columns = [
        col for col in data.columns
        if col not in numeric_data.columns
    ]

    elements.append(
        Paragraph(
            "Automated Data Analysis Report",
            title_style
        )
    )

    elements.append(
        Paragraph(
            "Stack Overflow Developer Survey Analytics",
            normal_style
        )
    )

    elements.append(Spacer(1, 15))

    # 1. Dataset Overview

    elements.append(
        Paragraph("1. Dataset Overview", heading_style)
    )

    overview_data = [
        ["Metric", "Value"],
        ["Total Rows", f"{len(data):,}"],
        ["Total Columns", f"{len(data.columns):,}"],
        [
            "Missing Values",
            f"{int(data.isnull().sum().sum()):,}"
        ],
        [
            "Duplicate Rows",
            f"{int(data.duplicated().sum()):,}"
        ],
        [
            "Numerical Columns",
            str(len(numeric_data.columns))
        ],
        [
            "Categorical Columns",
            str(len(categorical_columns))
        ]
    ]

    overview_table = Table(
        overview_data,
        repeatRows=1
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#1E3A8A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#EFF6FF")])
    ]))

    elements.append(overview_table)
    elements.append(Spacer(1, 15))

    # 2. Data Quality Report

    elements.append(
        Paragraph("2. Data Quality Report", heading_style)
    )

    quality_data = [[
        "Column",
        "Data Type",
        "Missing",
        "Missing %",
        "Unique Values"
    ]]

    for col in data.columns:

        missing = int(data[col].isnull().sum())

        missing_percentage = (
            data[col].isnull().mean() * 100
        )

        unique_values = int(data[col].nunique())

        quality_data.append([
            str(col)[:35],
            str(data[col].dtype),
            f"{missing:,}",
            f"{missing_percentage:.2f}%",
            f"{unique_values:,}"
        ])

    quality_table = Table(
        quality_data,
        repeatRows=1
    )

    quality_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#1E3A8A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#EFF6FF")])
    ]))

    elements.append(quality_table)
    elements.append(Spacer(1, 15))

    # 3. Numerical Descriptive Statistics

    elements.append(
        Paragraph(
            "3. Numerical Descriptive Statistics",
            heading_style
        )
    )

    if not numeric_data.empty:

        stats = numeric_data.describe().round(2)

        stats_data = [
            ["Statistic"] + [
                str(col)[:18]
                for col in stats.columns
            ]
        ]

        for index, row in stats.iterrows():

            stats_data.append(
                [str(index)] + [
                    (
                        f"{value:,.2f}"
                        if pd.notna(value)
                        and np.isfinite(value)
                        else "N/A"
                    )
                    for value in row
                ]
            )

        stats_table = Table(
            stats_data,
            repeatRows=1
        )

        stats_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1E3A8A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("PADDING", (0, 0), (-1, -1), 5)
        ]))

        elements.append(stats_table)

        elements.append(Spacer(1, 8))

        elements.append(
            Paragraph(
                "Note: Extreme values may affect the mean and "
                "standard deviation. Review potential outliers "
                "before drawing conclusions.",
                normal_style
            )
        )

    else:

        elements.append(
            Paragraph(
                "No numerical columns available.",
                normal_style
            )
        )

    elements.append(Spacer(1, 15))

    # 4. Categorical Columns Summary

    elements.append(
        Paragraph(
            "4. Categorical Columns Summary",
            heading_style
        )
    )

    categorical_summary = [[
        "Column",
        "Unique Values",
        "Most Frequent Value",
        "Frequency"
    ]]

    for col in categorical_columns:

        mode_values = data[col].mode(dropna=True)

        if not mode_values.empty:

            most_frequent = str(
                mode_values.iloc[0]
            )[:40]

            frequency = int(
                (data[col] == mode_values.iloc[0]).sum()
            )

        else:

            most_frequent = "N/A"
            frequency = 0

        categorical_summary.append([
            str(col)[:30],
            f"{data[col].nunique():,}",
            most_frequent,
            f"{frequency:,}"
        ])

    if len(categorical_summary) > 1:

        categorical_table = Table(
            categorical_summary,
            repeatRows=1
        )

        categorical_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1E3A8A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#EFF6FF")])
        ]))

        elements.append(categorical_table)

    else:

        elements.append(
            Paragraph(
                "No categorical columns available.",
                normal_style
            )
        )

    doc.build(elements)

    output.seek(0)

    return output.getvalue()
