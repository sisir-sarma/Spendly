
import sqlite3

conn = sqlite3.connect("expenses.db")

tables = conn.execute("""
    SELECT name FROM sqlite_master
    WHERE type = 'table'
""").fetchall()

for (table,) in tables:
    print(f"\nTable: {table}")

    columns = conn.execute(
        f"PRAGMA table_info({table})"
    ).fetchall()

    for column in columns:
        print("Column:", column[1], "| Type:", column[2])

    rows = conn.execute(
        f"SELECT * FROM {table} LIMIT 3"
    ).fetchall()

    print("Sample rows:", rows)

conn.close()
