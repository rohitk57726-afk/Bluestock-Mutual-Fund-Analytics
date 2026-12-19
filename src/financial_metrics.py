
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

NAV_FILE = BASE_DIR / "data" / "processed" / "nav_history.csv"
FUND_FILE = BASE_DIR / "data" / "processed" / "fund_master.csv"
INDEX_FILE = BASE_DIR / "data" / "processed" / "nifty50_index_history.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. BENCHMARK MAPPING
# --------------------------------------------------

BENCHMARK_MAP = {
    "NIFTY 100 TRI": "NIFTY100",
    "NIFTY 50 TRI": "NIFTY50",
    "NIFTY 500 TRI": "NIFTY500",
    "NIFTY Midcap 150 TRI": "NIFTY_MIDCAP150",
    "BSE 250 SmallCap TRI": "BSE_SMALLCAP",
    "CRISIL Dynamic Gilt Index": "CRISIL_GILT",
    "CRISIL Liquid Fund AI Index": "CRISIL_LIQUID"
}


# --------------------------------------------------
# 3. CALCULATE FINANCIAL METRICS
# --------------------------------------------------

def calculate_metrics(data, value_column):

    data = data.sort_values("date").copy()

    values = data[value_column].astype(float)

    daily_returns = values.pct_change().dropna()

    if len(values) < 2:
        return None

    beginning_value = values.iloc[0]
    ending_value = values.iloc[-1]

    if beginning_value <= 0 or ending_value <= 0:
        return None

    total_days = (
        data["date"].iloc[-1] - data["date"].iloc[0]
    ).days

    if total_days <= 0:
        return None

    absolute_return = (
        (ending_value / beginning_value) - 1
    ) * 100

    cagr = (
        (ending_value / beginning_value)
        ** (365.25 / total_days) - 1
    ) * 100

    annualized_volatility = (
        daily_returns.std() * np.sqrt(252) * 100
    )

    running_peak = values.cummax()

    drawdown = (
        (values / running_peak) - 1
    ) * 100

    max_drawdown = drawdown.min()

    return {
        "start_date": data["date"].iloc[0].date(),
        "end_date": data["date"].iloc[-1].date(),
        "observations": len(data),
        "absolute_return_pct": round(absolute_return, 2),
        "cagr_pct": round(cagr, 2),
        "annualized_volatility_pct": round(
            annualized_volatility, 2
        ),
        "max_drawdown_pct": round(max_drawdown, 2)
    }


# --------------------------------------------------
# 4. LOAD DATA
# --------------------------------------------------

print("\nLoading datasets...")

nav = pd.read_csv(NAV_FILE)
funds = pd.read_csv(FUND_FILE)
indices = pd.read_csv(INDEX_FILE)

nav["date"] = pd.to_datetime(nav["date"])
indices["date"] = pd.to_datetime(indices["date"])

nav["amfi_code"] = nav["amfi_code"].astype(str)
funds["amfi_code"] = funds["amfi_code"].astype(str)

nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
indices["close_value"] = pd.to_numeric(
    indices["close_value"], errors="coerce"
)

nav = nav.dropna(subset=["amfi_code", "date", "nav"])
indices = indices.dropna(
    subset=["date", "index_name", "close_value"]
)

nav = nav.sort_values(["amfi_code", "date"])
indices = indices.sort_values(["index_name", "date"])

print("NAV records:", len(nav))
print("Fund records:", len(funds))
print("Index records:", len(indices))


# --------------------------------------------------
# 5. CALCULATE DAILY RETURNS
# --------------------------------------------------

print("\nCalculating daily returns...")

nav["daily_return_pct"] = (
    nav.groupby("amfi_code")["nav"].pct_change() * 100
)

nav.to_csv(
    OUTPUT_DIR / "daily_returns.csv",
    index=False
)

print("Saved: data/processed/daily_returns.csv")


# --------------------------------------------------
# 6. CALCULATE FUND-LEVEL METRICS
# --------------------------------------------------

print("\nCalculating fund-level metrics...")

fund_results = []

for code, group in nav.groupby("amfi_code"):

    metrics = calculate_metrics(group, "nav")

    if metrics is None:
        continue

    fund_info = funds[funds["amfi_code"] == code]

    if fund_info.empty:
        continue

    fund_info = fund_info.iloc[0]

    result = {
        "amfi_code": code,
        "scheme_name": fund_info["scheme_name"],
        "fund_house": fund_info["fund_house"],
        "category": fund_info["category"],
        "benchmark": fund_info["benchmark"],
        **metrics
    }

    fund_results.append(result)


fund_metrics = pd.DataFrame(fund_results)

fund_metrics.to_csv(
    OUTPUT_DIR / "fund_metrics.csv",
    index=False
)

print("Saved: data/processed/fund_metrics.csv")


# --------------------------------------------------
# 7. FUND VS BENCHMARK COMPARISON
# --------------------------------------------------

print("\nComparing funds with available benchmarks...")

benchmark_results = []

for _, fund in funds.iterrows():

    code = fund["amfi_code"]
    benchmark_name = fund["benchmark"]

    index_name = BENCHMARK_MAP.get(benchmark_name)

    if index_name is None:
        continue

    fund_data = nav[nav["amfi_code"] == code][
        ["date", "nav"]
    ].copy()

    index_data = indices[
        indices["index_name"] == index_name
    ][["date", "close_value"]].copy()

    # Match only common dates
    comparison = pd.merge(
        fund_data,
        index_data,
        on="date",
        how="inner"
    )

    comparison = comparison.sort_values("date")

    if len(comparison) < 2:
        continue

    fund_result = calculate_metrics(
        comparison.rename(columns={"nav": "value"}),
        "value"
    )

    index_result = calculate_metrics(
        comparison.rename(columns={"close_value": "value"}),
        "value"
    )

    if fund_result is None or index_result is None:
        continue

    benchmark_results.append({
        "amfi_code": code,
        "scheme_name": fund["scheme_name"],
        "benchmark": benchmark_name,
        "index_name": index_name,
        "matched_observations": len(comparison),
        "start_date": comparison["date"].iloc[0].date(),
        "end_date": comparison["date"].iloc[-1].date(),
        "fund_absolute_return_pct": fund_result[
            "absolute_return_pct"
        ],
        "benchmark_absolute_return_pct": index_result[
            "absolute_return_pct"
        ],
        "fund_cagr_pct": fund_result["cagr_pct"],
        "benchmark_cagr_pct": index_result["cagr_pct"],
        "fund_volatility_pct": fund_result[
            "annualized_volatility_pct"
        ],
        "benchmark_volatility_pct": index_result[
            "annualized_volatility_pct"
        ],
        "fund_max_drawdown_pct": fund_result[
            "max_drawdown_pct"
        ],
        "benchmark_max_drawdown_pct": index_result[
            "max_drawdown_pct"
        ],
        "cagr_difference_pct_points": round(
            fund_result["cagr_pct"] - index_result["cagr_pct"],
            2
        )
    })


benchmark_comparison = pd.DataFrame(benchmark_results)

benchmark_comparison.to_csv(
    OUTPUT_DIR / "benchmark_comparison.csv",
    index=False
)

print("Saved: data/processed/benchmark_comparison.csv")


# --------------------------------------------------
# 8. DISPLAY RESULTS
# --------------------------------------------------

print("\n========== FUND FINANCIAL METRICS ==========")

if not fund_metrics.empty:
    print(
        fund_metrics[
            [
                "scheme_name",
                "absolute_return_pct",
                "cagr_pct",
                "annualized_volatility_pct",
                "max_drawdown_pct"
            ]
        ].to_string(index=False)
    )

print("\n========== BENCHMARK COMPARISON ==========")

if not benchmark_comparison.empty:
    print(
        benchmark_comparison[
            [
                "scheme_name",
                "benchmark",
                "fund_cagr_pct",
                "benchmark_cagr_pct",
                "cagr_difference_pct_points"
            ]
        ].to_string(index=False)
    )

print("\nFunds with benchmark comparison:", len(benchmark_comparison))
print("Total funds analyzed:", len(fund_metrics))

print("\nFINANCIAL ANALYTICS COMPLETED SUCCESSFULLY!")
