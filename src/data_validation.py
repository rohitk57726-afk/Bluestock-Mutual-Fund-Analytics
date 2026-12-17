import pandas as pd
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
for file in RAW_DIR.glob("*.csv"):
    print("\n", "=" * 55)
    print("Checking: ", file.name)
    try:
        df = pd.read_csv(file)
        print("Rows: ", len(df))
        print("Columns: ",len(df.columns))

        #Missing values

        print("\nMissing Values: ")
        print(df.isnull().sum())

        # Duplicate records

        print("\nDuplicate Rows: ")
        print(df.duplicated().sum())

        # NAV validation if NAV column exists

        nav_column = next(
            (col for col in df.columns
             if col.lower() == "nav"),
             None
        )
        if nav_column: 
            nav = pd.to_numeric(
                df[nav_column], errors = "coerce"
            )
            print("\nInvalid NAV values: ")
            print(nav.isna().sum())
            print("Non-positive NAV values: ")
            print((nav <= 0).sum())
        print("\nData types: ")
        print(df.dtypes)
    except Exception as e:
        print("Validation failed: ",e)