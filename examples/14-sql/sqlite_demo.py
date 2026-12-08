from pathlib import Path
import sqlite3

source = Path(__file__).with_name("joins.sql").read_text(encoding="utf-8")
setup, query = source.split("SELECT s.code", 1)
with sqlite3.connect(":memory:") as db:
    db.executescript(setup)
    for code, title, student in db.execute("SELECT s.code" + query):
        print(code, title, student if student is not None else "NULL")
