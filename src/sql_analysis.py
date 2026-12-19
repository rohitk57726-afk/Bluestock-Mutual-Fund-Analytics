
import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = "data/mutual_fund.db"
SQL_PATH = Path("sql/analysis_queries.sql")

# Connect to database
connection = sqlite3.connect(DB_PATH)

# Read SQL file
with open(SQL_PATH, "r", encoding="utf-8") as file:
    sql_content = file.read()

# Separate individual queries
queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

print("=" * 65)
print("MUTUAL FUND ANALYTICS - SQL ANALYSIS")
print("=" * 65)

# Execute each query
for index, query in enumerate(queries, start=1):

    print(f"\n\nQUERY {index}")
    print("-" * 65)

    try:
        result = pd.read_sql_query(query, connection)

        if result.empty:
            print("No records found.")
        else:
            print(result.to_string(index=False))

    except Exception as error:
        print("Query execution failed:", error)

connection.close()

print("\n" + "=" * 65)
print("SQL ANALYSIS COMPLETED")
print("=" * 65)
