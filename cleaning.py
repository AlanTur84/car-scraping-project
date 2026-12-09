import pandas as pd


def clean_data(df):

    df = df.copy()

    # Remove spaces from text columns
    for column in df.select_dtypes(include="object").columns:

        df[column] = df[column].apply(
            lambda x: x.strip() if isinstance(x, str) else x
        )

    # Replace empty strings with missing values
    df = df.replace("", pd.NA)

    # Convert numeric columns
    numeric_columns = [
        "year",
        "price",
        "mileage"
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = (
                df[column]
                .astype("string")
                .str.replace(r"[^0-9]", "", regex=True)
            )

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Remove records without essential information
    essential_columns = [
        column
        for column in ["brand", "model", "price"]
        if column in df.columns
    ]

    if essential_columns:

        df = df.dropna(
            subset=essential_columns
        )

    # Reset index
    df = df.reset_index(drop=True)

    return df