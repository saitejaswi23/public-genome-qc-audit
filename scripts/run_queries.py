"""Run every query in sql/queries.sql against results/genomeqc.db and print the tables.
Usage:  python3 scripts/run_queries.py
"""
import sqlite3
import pandas as pd

con = sqlite3.connect("results/genomeqc.db")
for block in [b.strip() for b in open("sql/queries.sql").read().split(";") if b.strip()]:
    print("\n" + block.splitlines()[0])
    print(pd.read_sql_query(block, con).to_string(index=False))
