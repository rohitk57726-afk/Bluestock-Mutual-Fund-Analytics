# Bluestock Mutual Fund Analytics

An interactive data analytics project built using Python, Pandas, SQL, SQLite, and Streamlit. The project explores mutual fund datasets, calculates financial performance metrics, compares funds with benchmark indices, and presents investor and SIP trends through an interactive dashboard.

## 1. Project Overview

The objective of this project is to analyze mutual fund data and create an interactive dashboard that helps users explore:

- Mutual fund details and categories
- Fund performance and historical NAV
- CAGR, absolute returns, volatility, and maximum drawdown
- Fund versus benchmark comparisons
- Assets Under Management (AUM)
- SIP and investor transaction trends
- Portfolio holdings and sector allocation
- Data validation and quality audit findings

**Data source:** Bluestock-provided project dataset.

**Important:** The dataset's financial accuracy has not been independently verified. Calculated returns and comparisons are analytical outputs from the supplied data, not verified real-world investment performance or investment recommendations.

## 2. Technologies Used

- Python
- Pandas
- NumPy
- SQLite
- SQL
- Streamlit
- CSV datasets

## 3. Project Structure

```text
mutual-fund-analytics/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── mutual_fund.db
│
├── notebooks/
│
├── reports/
│   ├── data_validation_report.txt
│   ├── sql_analysis_report.txt
│   └── data_quality_audit.txt
│
├── sql/
│   └── analysis_queries.sql
│
├── src/
│   ├── data_ingestion.py
│   ├── data_validation.py
│   ├── data_cleaning.py
│   ├── database.py
│   ├── verify_database.py
│   ├── sql_analysis.py
│   ├── financial_metrics.py
│   └── live_nav_fetch.py
│
├── requirements.txt
└── README.md
```

The structure above shows the principal project files. Keep any additional existing project files in their current folders.

## 4. Dashboard Modules

The Streamlit dashboard contains seven sections:

1. **Dashboard Overview:** Fund statistics, AUM, SIP inflows, and category distribution.
2. **Fund Explorer:** Search and filter funds by category and fund house.
3. **Financial Performance:** Historical NAV, daily returns, CAGR, volatility, and drawdown.
4. **Benchmark Comparison:** Compare fund performance metrics with mapped benchmark indices.
5. **SIP & Investor Analytics:** SIP trends, account growth, transaction analysis, and city-tier analysis.
6. **Portfolio Holdings:** Sector allocation and individual stock holdings.
7. **Data Quality Report:** Validation results, financial data audit, and SQL analysis reports.

## 5. Installation and Setup

### Step 1: Clone or download the project

Open PowerShell in the project directory.

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## 6. Running the Project

To launch the interactive dashboard:

```powershell
python -m streamlit run dashboard/app.py
```

Open the local URL shown in the terminal, normally:

```text
http://localhost:8501
```

Keep the terminal running while using the dashboard.

## 7. Data Processing Workflow

The main processing scripts can be executed in the following order:

```powershell
python src/data_validation.py
python src/data_cleaning.py
python src/database.py
python src/verify_database.py
python src/sql_analysis.py
python src/financial_metrics.py
```

The workflow validates and cleans the supplied datasets, imports processed data into SQLite, performs SQL analysis, and calculates financial metrics.

Run the Streamlit dashboard after the required processed datasets and reports have been generated.

## 8. Financial Metrics

The project calculates:

- **Absolute Return:** Percentage change between beginning and ending values.
- **CAGR:** Annualized growth rate over the observation period.
- **Annualized Volatility:** Standard deviation of daily returns annualized using 252 trading days.
- **Maximum Drawdown:** Largest peak-to-trough decline in the observed value series.
- **Benchmark Comparison:** Fund and benchmark metrics calculated over matched dates.

These calculations depend on the quality and consistency of the supplied data.

## 9. Reports Generated

The `reports/` directory contains:

- `data_validation_report.txt` – dataset validation findings.
- `sql_analysis_report.txt` – outputs from SQL-based analysis.
- `data_quality_audit.txt` – documented data-quality observations and limitations.

## 10. Data Quality and Limitations

The supplied dataset was checked for missing values, duplicate records, formatting issues, and inconsistencies.

The audit identified areas requiring caution, including unusual differences between some regular and direct plan NAV return series and anomalies in certain supplied SIP records.

These observations are documented rather than silently altered. The source dataset has not been independently authenticated.

## 11. Academic Project Disclaimer

This project is developed for educational and analytical purposes. It does not provide financial advice, verified investment recommendations, or guarantees of future mutual fund performance.

All analysis is based on the datasets supplied for the project.

---

**Project:** Bluestock Mutual Fund Analytics  
**Tools:** Python, Pandas, SQL, SQLite, Streamlit  
**Project Type:** Data Analytics and Financial Analysis