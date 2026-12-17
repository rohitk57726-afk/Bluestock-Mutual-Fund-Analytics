import pandas as pd
from pathlib import Path
#Project directory
BASE_DIR = Path(__file__).resolve().parent.parent
#Raw data directory
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
#Find all CSV files
csv_files = list(RAW_DATA_DIR.glob("*.csv"))
print("Total CSV files found: ", len(csv_files))

#Read and Inspect every CSV file
for file in csv_files:
    print("\n" + "=" * 50)
    print("File Name: ",file.name)
    try:
        df = pd.read_csv(file)

        #Dataset Dimensions
        print("\nShape: ",df.shape)

        # Column Data Types
        print("\nData Types: ")
        print(df.dtypes)

        #First Five Records
        print("\nFirst 5 Rows: ")
        print(df.head())

        #Missing Values
        print("\nMissing Values: ")
        print(df.isnull().sum())

        #Duplicate Records
        print("\nDuplicate Rows: ", df.duplicated().sum())
    except Exception as e:
        print("Error Reading File: ", e)