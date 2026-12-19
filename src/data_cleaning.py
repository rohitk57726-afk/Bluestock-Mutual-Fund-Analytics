
import pandas as pd
from pathlib import Path

# Project folders
RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Numeric columns that need conversion
NUMERIC_COLUMNS = {
    "aum_history.csv": [
        "aum_lakh_crore", "aum_crore", "num_schemes"
    ],
    "category_net_inflow.csv": [
        "net_inflow_crore"
    ],
    "folio_trends.csv": [
        "total_folios_crore", "equity_folios_crore",
        "debt_folios_crore", "hybrid_folios_crore",
        "others_folios_crore"
    ],
    "fund_holdings.csv": [
        "weight_pct", "market_value_cr", "current_price_inr"
    ],
    "fund_master.csv": [
        "expense_ratio_pct", "exit_load_pct",
        "min_sip_amount", "min_lumpsum_amount"
    ],
    "fund_performance.csv": [
        "return_1yr_pct", "return_3yr_pct",
        "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio",
        "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "aum_crore",
        "expense_ratio_pct", "morningstar_rating"
    ],
    "hdfc_top100_nav.csv": ["nav"],
    "investor_transactions.csv": [
        "amount_inr", "annual_income_lakh"
    ],
    "nav_history.csv": ["nav"],
    "nifty50_index_history.csv": ["close_value"],
    "sip_monthly_trends.csv": [
        "sip_inflow_crore", "active_sip_accounts_crore",
        "new_sip_accounts_lakh", "sip_aum_lakh_crore",
        "yoy_growth_pct"
    ]
}

# Date columns
DATE_COLUMNS = {
    "aum_history.csv": ["date"],
    "category_net_inflow.csv": ["month"],
    "folio_trends.csv": ["month"],
    "fund_holdings.csv": ["portfolio_date"],
    "fund_master.csv": ["launch_date"],
    "hdfc_top100_nav.csv": ["date"],
    "investor_transactions.csv": ["transaction_date"],
    "nav_history.csv": ["date"],
    "nifty50_index_history.csv": ["date"],
    "sip_monthly_trends.csv": ["month"]
}

# Identifier columns: preserve them as text
ID_COLUMNS = {
    "fund_master.csv": ["amfi_code"],
    "fund_performance.csv": ["amfi_code"],
    "fund_holdings.csv": ["amfi_code"],
    "investor_transactions.csv": ["investor_id", "amfi_code"],
    "nav_history.csv": ["amfi_code"]
}


def clean_dataset(filename):

    input_path = RAW_DIR / filename
    output_path = PROCESSED_DIR / filename

    print("\n" + "=" * 55)
    print("Cleaning:", filename)
    print("=" * 55)

    df = pd.read_csv(input_path)

    original_rows = len(df)

    # Remove extra spaces from text columns
    for column in df.select_dtypes(include=["object", "string"]).columns:
        df[column] = df[column].astype("string").str.strip()

    # Convert identifier columns to text
    for column in ID_COLUMNS.get(filename, []):
        df[column] = df[column].astype("string").str.strip()

    # Convert numeric columns
    for column in NUMERIC_COLUMNS.get(filename, []):
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column], errors="coerce"
            )

    # Convert date columns
    for column in DATE_COLUMNS.get(filename, []):
        if column in df.columns:
            parsed_dates = pd.to_datetime(
                df[column], errors="coerce"
            )

            invalid_dates = parsed_dates.isna().sum()
            print(f"Invalid dates in {column}: {invalid_dates}")

            if column == "month":
                df[column] = parsed_dates.dt.strftime("%Y-%m")
            else:
                df[column] = parsed_dates.dt.strftime("%Y-%m-%d")

    # Remove exact duplicate rows
    df = df.drop_duplicates()

    # Save cleaned data
    df.to_csv(output_path, index=False)

    print("Original rows:", original_rows)
    print("Cleaned rows:", len(df))
    print("Removed duplicates:", original_rows - len(df))
    print("Remaining missing values:", df.isnull().sum().sum())
    print("Saved to:", output_path)


def main():

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    if not csv_files:
        print("No CSV files found in data/raw/")
        return

    print("Total CSV files found:", len(csv_files))

    for file_path in csv_files:
        clean_dataset(file_path.name)

    print("\n" + "=" * 55)
    print("DATA CLEANING COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    main()
