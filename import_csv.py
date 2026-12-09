
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "car_listings.db"


def import_csv_files():

    csv_files = {
        "raw_dakar_auto": DATA_DIR / "dakar_auto.csv",
        "raw_gaaraas": DATA_DIR / "gaaraas.csv"
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:

        for table_name, csv_path in csv_files.items():

            if not csv_path.exists():

                print(f"CSV file not found: {csv_path}")
                continue

            count = conn.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]

            if count == 0:

                df = pd.read_csv(csv_path)

                df.to_sql(
                    table_name,
                    conn,
                    if_exists="replace",
                    index=False
                )

                print(
                    f"{len(df)} rows imported into {table_name}."
                )

            else:

                print(
                    f"{table_name} already contains "
                    f"{count} rows. Skipped."
                )


if __name__ == "__main__":

    from database import create_tables

    create_tables()
    import_csv_files()
