import requests
import pandas as pd
from pathlib import Path

# PROJECT PATH

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# HDFC FUND DETAILS

SCHEME_CODE = 125497
EXPECTED_NAME = "HDFC Top 100 Fund - Direct Plan - Growth"
EXPECTED_FUND_HOUSE = "HDFC Mutual Fund"
EXPECTED_CATEGORY = "Equity Scheme - Large Cap Fund"
EXPECTED_ISIN = "INF179K01BB2"
URL = f"https://api.mfapi.in/mf/{SCHEME_CODE}"

# FETCH API DATA

try:
    print("Connecting to MFAPI...")
    response = requests.get(URL, timeout=30)
    response.raise_for_status()
    result = response.json()
    if result.get("status") != "SUCCESS":
        raise ValueError("API request unsuccessful")

    # EXTRACT METADATA

    metadata = result.get("meta", {})
    scheme_name = metadata.get("scheme_name")
    fund_house = metadata.get("fund_house")
    scheme_category = metadata.get("scheme_category")
    isin = metadata.get("isin_growth")
    print("\nHDFC MUTUAL FUND DETAILS")
    print("-" * 40)
    print("Fund House:", fund_house)
    print("Scheme Name:", scheme_name)
    print("Scheme Code:", metadata.get("scheme_code"))
    print("Scheme Type:", metadata.get("scheme_type"))
    print("Category:", scheme_category)
    print("Growth ISIN:", isin)

    # VERIFY FUND DETAILS

    if str(metadata.get("scheme_code")) != str(SCHEME_CODE):
        raise ValueError("Scheme code mismatch")
    if scheme_name != EXPECTED_NAME:
        raise ValueError("Scheme name mismatch")
    if fund_house != EXPECTED_FUND_HOUSE:
        raise ValueError("Fund house mismatch")
    if scheme_category != EXPECTED_CATEGORY:
        raise ValueError("Category mismatch")
    if isin != EXPECTED_ISIN:
        raise ValueError("ISIN mismatch")
    print("\nAll scheme details verified successfully!")

    # EXTRACT NAV HISTORY

    df = pd.DataFrame(result.get("data", []))
    if df.empty:
        raise ValueError("No NAV records found")
    
    # Convert NAV into numeric format
    df["nav"] = pd.to_numeric(
        df["nav"],
        errors="coerce"
    )

    # Convert date into datetime

    df["date"] = pd.to_datetime(
        df["date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    # Add scheme information

    df["scheme_code"] = SCHEME_CODE
    df["scheme_name"] = scheme_name
    df["fund_house"] = fund_house
    df["scheme_category"] = scheme_category
    df["isin"] = isin

    # Arrange columns

    df = df[
        [
            "scheme_code",
            "scheme_name",
            "fund_house",
            "scheme_category",
            "isin",
            "date",
            "nav"
        ]
    ]

    # Sort by date

    df = df.sort_values(
        by="date",
        ascending=True
    ).reset_index(drop=True)

    # DATA QUALITY CHECKS

    print("\nDATA QUALITY REPORT")
    print("-" * 40)
    print("Total Records:", len(df))
    print("\nMissing Values:")
    print(df.isnull().sum())
    print("\nDuplicate Rows:", df.duplicated().sum())
    print(
        "Duplicate Dates:",
        df["date"].duplicated().sum()
    )
    print(
        "Invalid NAV:",
        df["nav"].isna().sum()
    )
    print(
        "Non-positive NAV:",
        (df["nav"] <= 0).sum()
    )

    # SAVE CSV FILE

    output_file = RAW_DIR / "hdfc_top100_nav.csv"
    df.to_csv(output_file, index=False)
    print("\nNAV data saved successfully!")
    print("File Location:", output_file)

    # DISPLAY DATA

    print("\nFIRST 5 RECORDS")
    print(df.head())
    print("\nLAST 5 RECORDS")
    print(df.tail())
    print("\nNAV STATISTICS")
    print(df["nav"].describe())
except requests.exceptions.RequestException as e:
    print("\nAPI Connection Error:", e)
except (ValueError, KeyError) as e:
    print("\nData Processing Error:", e)
except Exception as e:
    print("\nUnexpected Error:", e)
