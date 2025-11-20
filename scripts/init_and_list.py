import sys, pathlib
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))
from db import init_db
import sqlite3

print('Running init_db...')
init_db()
conn = sqlite3.connect('easyship.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
rows = cur.fetchall()
for r in rows:
    print(r[0])
conn.close()
