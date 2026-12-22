import pandas as pd
import io


def detect_data_types(data):
    """
    Detect numerical and categorical columns.
    Also detects numeric values stored as text.
    """

    numeric_data = data.copy()
    detected_numeric = []

    for col in data.columns:

        if pd.api.types.is_numeric_dtype(data[col]):
            numeric_data[col] = pd.to_numeric(
                data[col], errors="coerce"
            )
            detected_numeric.append(col)
            continue

        converted = pd.to_numeric(
            data[col], errors="coerce"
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
    """
    Convert a DataFrame to CSV bytes.
    """
    return data.to_csv(index=False).encode("utf-8-sig")


def get_excel_bytes(data):
    """
    Convert a DataFrame to Excel bytes.
    """
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        data.to_excel(
            writer,
            index=False,
            sheet_name="Exported Data"
        )

    return output.getvalue()