
import sqlite3

connection = sqlite3.connect("data/mutual_fund.db")

query = """
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name;
"""

tables = connection.execute(query).fetchall()

print("TOTAL TABLES:", len(tables))
print("\nDATABASE TABLES:")

for table in tables:
    print(table[0])
print("\nTABLE RECORD COUNTS:")

for table in tables:
    table_name = table[0]

    count_query = f'SELECT COUNT(*) FROM "{table_name}"'

    count = connection.execute(count_query).fetchone()[0]

    print(f"{table_name}: {count} rows")

connection.close()
