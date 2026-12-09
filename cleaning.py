
import re
import pandas as pd


def convert_to_number(value, column):

    if pd.isna(value):
        return None

    text = str(value).strip().lower()

    if not text:
        return None

    # Extract number while preserving decimal values
    match = re.search(
        r"\d+(?:[.,]\d+)?",
        text.replace(" ", "")
    )

    if not match:
        return None

    number_text = match.group(0).replace(",", ".")

    try:
        number = float(number_text)
    except ValueError:
        return None

    # Convert prices expressed in millions
    if column == "price" and any(
        unit in text
        for unit in ["million", "millions", "mn"]
    ):
        number *= 1_000_000

    return int(number) if number.is_integer() else number


def clean_data(df):

    df = df.copy()

    # Remove unnecessary spaces
    for column in df.select_dtypes(include="object").columns:

        df[column] = df[column].apply(
            lambda value: value.strip()
            if isinstance(value, str)
            else value
        )

    df = df.replace("", pd.NA)

    # Convert numerical columns
    for column in ["year", "price", "mileage"]:

        if column in df.columns:

            df[column] = df[column].apply(
                lambda value: convert_to_number(
                    value,
                    column
                )
            )

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Remove rows without essential information
    essential_columns = [
        column
        for column in ["brand", "model", "price"]
        if column in df.columns
    ]

    if essential_columns:
        df = df.dropna(subset=essential_columns)

    df = df.reset_index(drop=True)

    return df
