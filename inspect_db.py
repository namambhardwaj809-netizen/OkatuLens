
import sqlite3

connection = sqlite3.connect("data/okatulens.db")
cursor = connection.cursor()

cursor.execute("""
    SELECT name, sql
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
""")

tables = cursor.fetchall()

for table_name, table_sql in tables:
    print("\nTABLE:", table_name)
    print(table_sql)

connection.close()
