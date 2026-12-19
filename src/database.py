
import pandas as pd
import sqlite3
from pathlib import Path

# Folder paths
PROCESSED_DIR = Path("data/processed")
DB_DIR = Path("data")
DB_PATH = DB_DIR / "mutual_fund.db"

# Ensure database folder exists
DB_DIR.mkdir(parents=True, exist_ok=True)


def create_database():

    # Connect to SQLite database
    connection = sqlite3.connect(DB_PATH)

    print("=" * 55)
    print("MUTUAL FUND ANALYTICS DATABASE")
    print("=" * 55)

    csv_files = sorted(PROCESSED_DIR.glob("*.csv"))

    if not csv_files:
        print("No processed CSV files found.")
        connection.close()
        return

    for file in csv_files:

        # Read CSV
        df = pd.read_csv(file)

        # Convert filename into table name
        table_name = file.stem

        # Import dataframe into SQLite
        df.to_sql(
            table_name,
            connection,
            if_exists="replace",
            index=False
        )

        print(
            f"Imported: {table_name} | "
            f"Rows: {len(df)} | "
            f"Columns: {len(df.columns)}"
        )

    connection.close()

    print("\nDatabase created successfully!")
    print("Database location:", DB_PATH)


if __name__ == "__main__":
    create_database()
