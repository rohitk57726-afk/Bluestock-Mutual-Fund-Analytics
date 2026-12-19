
from pathlib import Path

import pandas as pd
import streamlit as st


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Bluestock Mutual Fund Analytics",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"


# =====================================================
# 2. LOAD DATA
# =====================================================

@st.cache_data
def load_data(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    return pd.read_csv(path)


# =====================================================
# 3. LOAD REPORTS WITH ENCODING SUPPORT
# =====================================================

@st.cache_data
def load_reports(filename):

    path = REPORT_DIR / filename

    if not path.exists():
        return f"Report file not found: {filename}"

    try:
        raw = path.read_bytes()

        # Detect UTF-16 BOM
        if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
            return raw.decode("utf-16")

        # Try UTF-8
        try:
            return raw.decode("utf-8-sig")

        except UnicodeDecodeError:
            # Windows encoding fallback
            return raw.decode("cp1252", errors="replace")

    except OSError as e:
        return f"Unable to read report: {e}"


# =====================================================
# 4. LOAD ALL PROJECT DATA
# =====================================================

try:

    funds = load_data("fund_master.csv")
    metrics = load_data("fund_metrics.csv")
    benchmarks = load_data("benchmark_comparison.csv")

    aum = load_data("aum_history.csv")
    inflows = load_data("category_net_inflow.csv")

    sip = load_data("sip_monthly_trends.csv")
    folios = load_data("folio_trends.csv")

    holdings = load_data("fund_holdings.csv")
    transactions = load_data("investor_transactions.csv")

    performance = load_data("fund_performance.csv")
    daily_returns = load_data("daily_returns.csv")

except Exception as e:

    st.error(f"Error loading project data: {e}")
    st.stop()


# =====================================================
# 5. DATA PREPARATION
# =====================================================

date_columns = [
    (aum, "date"),
    (holdings, "portfolio_date"),
    (transactions, "transaction_date"),
    (daily_returns, "date")
]

for df, column in date_columns:
    df[column] = pd.to_datetime(
        df[column],
        errors="coerce"
    )


# Convert month columns

for df in [sip, folios, inflows]:
    df["month"] = df["month"].astype(str)


# Convert fund codes to strings

for df in [
    funds,
    metrics,
    benchmarks,
    holdings,
    daily_returns
]:

    if "amfi_code" in df.columns:
        df["amfi_code"] = (
            df["amfi_code"]
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
        )


# Convert numeric columns safely

numeric_columns = {
    "funds": [
        "expense_ratio_pct",
        "exit_load_pct",
        "min_sip_amount",
        "min_lumpsum_amount"
    ],

    "metrics": [
        "absolute_return_pct",
        "cagr_pct",
        "annualized_volatility_pct",
        "max_drawdown_pct"
    ],

    "sip": [
        "sip_inflow_crore",
        "active_sip_accounts_crore",
        "new_sip_accounts_lakh",
        "sip_aum_lakh_crore",
        "yoy_growth_pct"
    ],

    "transactions": [
        "amount_inr"
    ],

    "holdings": [
        "weight_pct",
        "market_value_cr",
        "current_price_inr"
    ]
}

dataframes = {
    "funds": funds,
    "metrics": metrics,
    "sip": sip,
    "transactions": transactions,
    "holdings": holdings
}

for df_name, columns in numeric_columns.items():

    df = dataframes[df_name]

    for column in columns:

        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )


# =====================================================
# 6. APPLICATION HEADER
# =====================================================

st.title("📊 Bluestock Mutual Fund Analytics")

st.caption(
    "An interactive analytics dashboard for mutual fund "
    "performance, investors, SIP trends and portfolio holdings."
)

st.warning(
    "Data Disclaimer: This dashboard uses the dataset "
    "provided by Bluestock. Its financial accuracy has "
    "not been independently verified. Calculated returns "
    "should not be treated as verified market performance."
)


# =====================================================
# 7. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("Navigation")

page = st.sidebar.selectbox(
    "Select Dashboard Section",
    [
        "Dashboard Overview",
        "Fund Explorer",
        "Financial Performance",
        "Benchmark Comparison",
        "SIP & Investor Analytics",
        "Portfolio Holdings",
        "Data Quality Report"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Bluestock Mutual Fund Analytics Project"
)


# =====================================================
# 8. DASHBOARD OVERVIEW
# =====================================================

if page == "Dashboard Overview":

    st.header("Dashboard Overview")

    latest_aum_date = aum["date"].max()

    latest_aum = aum[
        aum["date"] == latest_aum_date
    ]

    latest_sip = sip.iloc[-1]

    total_funds = funds["amfi_code"].nunique()

    total_nav_records = len(daily_returns)

    total_fund_houses = funds["fund_house"].nunique()

    total_categories = funds["category"].nunique()

    # KPI CARDS

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Funds",
        f"{total_funds:,}"
    )

    col2.metric(
        "Fund Houses",
        f"{total_fund_houses:,}"
    )

    col3.metric(
        "Categories",
        f"{total_categories:,}"
    )

    col4.metric(
        "NAV Records",
        f"{total_nav_records:,}"
    )

    st.divider()

    # AUM CHART

    st.subheader("Latest AUM by Fund House")

    if not latest_aum.empty:

        st.caption(
            f"Reporting date: {latest_aum_date:%d %b %Y}"
        )

        st.bar_chart(
            latest_aum.set_index("fund_house")["aum_crore"]
        )

    else:
        st.info("AUM data not available.")

    # SIP INFLOW

    st.subheader("Monthly SIP Inflow")

    st.line_chart(
        sip.set_index("month")["sip_inflow_crore"]
    )

    # SIP INDICATORS

    st.subheader("Latest SIP Indicators")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "SIP Inflow",
        f"₹{latest_sip['sip_inflow_crore']:,.0f} Cr"
    )

    c2.metric(
        "Active SIP Accounts",
        f"{latest_sip['active_sip_accounts_crore']:.2f} Cr"
    )

    c3.metric(
        "SIP AUM",
        f"{latest_sip['sip_aum_lakh_crore']:.2f} Lakh Cr"
    )

    # CATEGORY DISTRIBUTION

    st.subheader("Fund Category Distribution")

    category_count = funds["category"].value_counts()

    st.bar_chart(category_count)

    # CATEGORY INFLOW

    st.subheader("Latest Category Net Inflow")

    if not inflows.empty:

        latest_month = inflows["month"].max()

        latest_inflows = inflows[
            inflows["month"] == latest_month
        ]

        st.bar_chart(
            latest_inflows.set_index("category")[
                "net_inflow_crore"
            ]
        )


# =====================================================
# 9. FUND EXPLORER
# =====================================================

elif page == "Fund Explorer":

    st.header("Fund Explorer")

    col1, col2 = st.columns(2)

    categories = ["All"] + sorted(
        funds["category"].dropna().unique().tolist()
    )

    selected_category = col1.selectbox(
        "Select Fund Category",
        categories
    )

    fund_houses = ["All"] + sorted(
        funds["fund_house"].dropna().unique().tolist()
    )

    selected_house = col2.selectbox(
        "Select Fund House",
        fund_houses
    )

    filtered = funds.copy()

    if selected_category != "All":

        filtered = filtered[
            filtered["category"] == selected_category
        ]

    if selected_house != "All":

        filtered = filtered[
            filtered["fund_house"] == selected_house
        ]

    st.metric(
        "Matching Funds",
        len(filtered)
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Fund Details")

    if not filtered.empty:

        selected_fund = st.selectbox(
            "Choose a Fund",
            filtered["scheme_name"].tolist()
        )

        fund_details = filtered[
            filtered["scheme_name"] == selected_fund
        ].iloc[0]

        st.write("###", selected_fund)

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Fund House",
            fund_details["fund_house"]
        )

        c2.metric(
            "Category",
            fund_details["category"]
        )

        c3.metric(
            "Plan",
            fund_details["plan"]
        )

        st.write(
            "**Benchmark:**",
            fund_details["benchmark"]
        )

        st.write(
            "**Fund Manager:**",
            fund_details["fund_manager"]
        )

        st.write(
            "**Risk Category:**",
            fund_details["risk_category"]
        )

        expense_ratio = fund_details["expense_ratio_pct"]

        st.write(
            "**Expense Ratio:**",
            f"{expense_ratio:.2f}%"
            if pd.notna(expense_ratio)
            else "Not available"
        )

    else:

        st.info(
            "No funds found for the selected filters."
        )


# =====================================================
# 10. FINANCIAL PERFORMANCE
# =====================================================

elif page == "Financial Performance":

    st.header("Financial Performance Analysis")

    selected_fund = st.selectbox(
        "Select Fund",
        metrics["scheme_name"].tolist()
    )

    selected = metrics[
        metrics["scheme_name"] == selected_fund
    ].iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Absolute Return",
        f"{selected['absolute_return_pct']:.2f}%"
    )

    c2.metric(
        "CAGR",
        f"{selected['cagr_pct']:.2f}%"
    )

    c3.metric(
        "Annualized Volatility",
        f"{selected['annualized_volatility_pct']:.2f}%"
    )

    c4.metric(
        "Maximum Drawdown",
        f"{selected['max_drawdown_pct']:.2f}%"
    )

    st.caption(
        f"Observation period: {selected['start_date']} "
        f"to {selected['end_date']}"
    )

    fund_data = daily_returns[
        daily_returns["amfi_code"] == selected["amfi_code"]
    ].copy()

    fund_data = fund_data.sort_values("date")

    st.subheader("NAV History")

    if not fund_data.empty:

        nav_chart = fund_data.set_index("date")["nav"]

        st.line_chart(nav_chart)

    else:

        st.info("NAV history not available.")

    st.subheader("Daily Returns")

    if not fund_data.empty:

        returns_chart = fund_data.set_index("date")[
            "daily_return_pct"
        ]

        st.line_chart(returns_chart)

    st.subheader("All Fund Metrics")

    st.dataframe(
        metrics.sort_values(
            "cagr_pct",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 11. BENCHMARK COMPARISON
# =====================================================

elif page == "Benchmark Comparison":

    st.header("Fund vs Benchmark Comparison")

    selected_fund = st.selectbox(
        "Select Fund",
        benchmarks["scheme_name"].tolist()
    )

    selected = benchmarks[
        benchmarks["scheme_name"] == selected_fund
    ].iloc[0]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Fund CAGR",
        f"{selected['fund_cagr_pct']:.2f}%"
    )

    c2.metric(
        "Benchmark CAGR",
        f"{selected['benchmark_cagr_pct']:.2f}%"
    )

    c3.metric(
        "CAGR Difference",
        f"{selected['cagr_difference_pct_points']:.2f} pp"
    )

    st.write(
        "**Benchmark:**",
        selected["benchmark"]
    )

    st.write(
        "**Index Series:**",
        selected["index_name"]
    )

    st.write(
        "**Matched Observations:**",
        selected["matched_observations"]
    )

    comparison = pd.DataFrame({

        "Metric": [
            "Absolute Return",
            "CAGR",
            "Volatility",
            "Maximum Drawdown"
        ],

        "Fund": [
            selected["fund_absolute_return_pct"],
            selected["fund_cagr_pct"],
            selected["fund_volatility_pct"],
            selected["fund_max_drawdown_pct"]
        ],

        "Benchmark": [
            selected["benchmark_absolute_return_pct"],
            selected["benchmark_cagr_pct"],
            selected["benchmark_volatility_pct"],
            selected["benchmark_max_drawdown_pct"]
        ]

    })

    st.subheader("Comparison Table")

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("All Benchmark Comparisons")

    st.dataframe(
        benchmarks,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 12. SIP AND INVESTOR ANALYTICS
# =====================================================

elif page == "SIP & Investor Analytics":

    st.header("SIP & Investor Analytics")

    # SIP INFLOW

    st.subheader("Monthly SIP Inflow (₹ Crore)")

    st.line_chart(
        sip.set_index("month")["sip_inflow_crore"]
    )

    # SIP AUM

    st.subheader("Monthly SIP AUM (₹ Lakh Crore)")

    st.line_chart(
        sip.set_index("month")["sip_aum_lakh_crore"]
    )

    # ACTIVE ACCOUNTS

    st.subheader("Active SIP Accounts (Crore)")

    st.line_chart(
        sip.set_index("month")[
            "active_sip_accounts_crore"
        ]
    )

    # NEW ACCOUNTS

    st.subheader("New SIP Accounts (Lakh)")

    st.line_chart(
        sip.set_index("month")[
            "new_sip_accounts_lakh"
        ]
    )

    # YOY GROWTH

    st.subheader("SIP Year-on-Year Growth (%)")

    st.line_chart(
        sip.set_index("month")["yoy_growth_pct"]
    )

    st.subheader("SIP Monthly Data")

    st.dataframe(
        sip,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # INVESTOR TRANSACTIONS

    st.subheader("Investor Transactions")

    transaction_types = ["All"] + sorted(
        transactions["transaction_type"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_type = st.selectbox(
        "Transaction Type",
        transaction_types
    )

    investor_data = transactions.copy()

    if selected_type != "All":

        investor_data = investor_data[
            investor_data["transaction_type"] == selected_type
        ]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Transactions",
        f"{len(investor_data):,}"
    )

    c2.metric(
        "Unique Investors",
        f"{investor_data['investor_id'].nunique():,}"
    )

    c3.metric(
        "Transaction Amount",
        f"₹{investor_data['amount_inr'].sum():,.0f}"
    )

    st.subheader("Transactions by Type")

    type_count = investor_data[
        "transaction_type"
    ].value_counts()

    st.bar_chart(type_count)

    st.subheader("City Tier Analysis")

    tier_amount = investor_data.groupby(
        "city_tier"
    )["amount_inr"].sum()

    st.bar_chart(tier_amount)

    st.subheader("Transaction Records")

    st.dataframe(
        investor_data.head(500),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Showing maximum 500 filtered transaction records."
    )


# =====================================================
# 13. PORTFOLIO HOLDINGS
# =====================================================

elif page == "Portfolio Holdings":

    st.header("Portfolio Holdings Analysis")

    selected_fund = st.selectbox(
        "Select Fund",
        funds["scheme_name"].tolist()
    )

    fund_code = funds.loc[
        funds["scheme_name"] == selected_fund,
        "amfi_code"
    ].iloc[0]

    fund_holdings = holdings[
        holdings["amfi_code"] == fund_code
    ].copy()

    if not fund_holdings.empty:

        st.metric(
            "Total Holdings",
            len(fund_holdings)
        )

        st.subheader("Sector Allocation")

        sector_data = fund_holdings.groupby(
            "sector"
        )["weight_pct"].sum().sort_values(
            ascending=False
        )

        st.bar_chart(sector_data)

        st.subheader("Stock Holdings")

        st.dataframe(
            fund_holdings.sort_values(
                "weight_pct",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No portfolio holdings found for this fund."
        )


# =====================================================
# 14. DATA QUALITY REPORT
# =====================================================

elif page == "Data Quality Report":

    st.header("Data Quality & Validation")

    # VALIDATION REPORT

    st.subheader("Data Validation Report")

    validation_report = load_reports(
        "data_validation_report.txt"
    )

    st.text(validation_report)

    st.divider()

    # FINANCIAL AUDIT REPORT

    st.subheader("Financial Data Quality Audit")

    audit_report = load_reports(
        "data_quality_audit.txt"
    )

    st.text(audit_report)

    st.divider()

    # SQL REPORT

    st.subheader("SQL Analysis Report")

    sql_report = load_reports(
        "sql_analysis_report.txt"
    )

    st.text(sql_report)


# =====================================================
# 15. FOOTER
# =====================================================

st.divider()

st.caption(
    "Bluestock Mutual Fund Analytics | "
    "Academic Project | "
    "Data source: Bluestock-provided dataset"
)
