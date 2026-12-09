
import sqlite3
import pandas as pd
import os

DB_PATH = "data/car_listings.db"

# Create data directory if it does not exist
os.makedirs("data", exist_ok=True)


# Create database connection
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    return conn


# Create all database tables
def create_tables():

    conn = get_connection()
    c = conn.cursor()

    # No-Code Dakar-Auto data
    c.execute("""
        CREATE TABLE IF NOT EXISTS raw_dakar_auto (
            id INTEGER PRIMARY KEY AUTOINCREMENT
        )
    """)

    # No-Code Gaaraas data
    c.execute("""
        CREATE TABLE IF NOT EXISTS raw_gaaraas (
            id INTEGER PRIMARY KEY AUTOINCREMENT
        )
    """)

    # Selenium Dakar-Auto data
    c.execute("""
        CREATE TABLE IF NOT EXISTS dakar_auto (
            brand TEXT,
            model TEXT,
            year INTEGER,
            condition TEXT,
            price REAL,
            mileage REAL,
            transmission TEXT,
            fuel_type TEXT,
            seller TEXT,
            image_url TEXT,
            vehicle_category TEXT
        )
    """)

    # Selenium Gaaraas data
    c.execute("""
        CREATE TABLE IF NOT EXISTS gaaraas (
            brand TEXT,
            model TEXT,
            year INTEGER,
            price REAL,
            mileage REAL,
            gearbox_type TEXT,
            region TEXT
        )
    """)

    conn.commit()
    conn.close()


# Save Dakar-Auto Selenium data
def save_dakar_data(data):

    conn = get_connection()
    c = conn.cursor()

    columns = [
        "brand",
        "model",
        "year",
        "condition",
        "price",
        "mileage",
        "transmission",
        "fuel_type",
        "seller",
        "image_url",
        "vehicle_category"
    ]

    for row in data:

        values = tuple(row.get(column) for column in columns)

        # Check whether the exact same record already exists
        c.execute("""
            SELECT 1 FROM dakar_auto
            WHERE brand IS ?
            AND model IS ?
            AND year IS ?
            AND condition IS ?
            AND price IS ?
            AND mileage IS ?
            AND transmission IS ?
            AND fuel_type IS ?
            AND seller IS ?
            AND image_url IS ?
            AND vehicle_category IS ?
            LIMIT 1
        """, values)

        if c.fetchone() is None:

            c.execute("""
                INSERT INTO dakar_auto (
                    brand,
                    model,
                    year,
                    condition,
                    price,
                    mileage,
                    transmission,
                    fuel_type,
                    seller,
                    image_url,
                    vehicle_category
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, values)

    conn.commit()
    conn.close()


# Save Gaaraas Selenium data
def save_gaaraas_data(data):

    conn = get_connection()
    c = conn.cursor()

    columns = [
        "brand",
        "model",
        "year",
        "price",
        "mileage",
        "gearbox_type",
        "region"
    ]

    for row in data:

        values = tuple(row.get(column) for column in columns)

        c.execute("""
            SELECT 1 FROM gaaraas
            WHERE brand IS ?
            AND model IS ?
            AND year IS ?
            AND price IS ?
            AND mileage IS ?
            AND gearbox_type IS ?
            AND region IS ?
            LIMIT 1
        """, values)

        if c.fetchone() is None:

            c.execute("""
                INSERT INTO gaaraas (
                    brand,
                    model,
                    year,
                    price,
                    mileage,
                    gearbox_type,
                    region
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, values)

    conn.commit()
    conn.close()


# Load data from a database table
def load_data(table_name):

    allowed_tables = [
        "raw_dakar_auto",
        "raw_gaaraas",
        "dakar_auto",
        "gaaraas"
    ]

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    conn = get_connection()

    df = pd.read_sql_query(
        f"SELECT * FROM {table_name}",
        conn
    )

    conn.close()

    return df
