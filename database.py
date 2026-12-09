
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "car_listings.db"

DATA_DIR.mkdir(parents=True, exist_ok=True)


# Create database connection
def get_connection():
    return sqlite3.connect(DB_PATH)


# Create all database tables
def create_tables():

    with get_connection() as conn:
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


# Save Dakar-Auto Selenium data
def save_dakar_data(data):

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

    with get_connection() as conn:
        c = conn.cursor()

        for row in data:

            values = tuple(row.get(column) for column in columns)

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
                        brand, model, year, condition,
                        price, mileage, transmission,
                        fuel_type, seller, image_url,
                        vehicle_category
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, values)


# Save Gaaraas Selenium data
def save_gaaraas_data(data):

    columns = [
        "brand",
        "model",
        "year",
        "price",
        "mileage",
        "gearbox_type",
        "region"
    ]

    with get_connection() as conn:
        c = conn.cursor()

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
                        brand, model, year, price,
                        mileage, gearbox_type, region
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, values)


# Load data from database
def load_data(table_name):

    allowed_tables = [
        "raw_dakar_auto",
        "raw_gaaraas",
        "dakar_auto",
        "gaaraas"
    ]

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    with get_connection() as conn:

        df = pd.read_sql_query(
            f"SELECT * FROM {table_name}",
            conn
        )

    return df
