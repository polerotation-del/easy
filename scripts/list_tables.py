import sqlite3

conn = sqlite3.connect('easyship.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
rows = cur.fetchall()
if not rows:
    print('<no tables>')
else:
    for r in rows:
        print(r[0])
conn.close()
