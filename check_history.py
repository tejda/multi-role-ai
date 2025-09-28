import sqlite3

conn = sqlite3.connect("history.db")
cursor = conn.cursor()

cursor.execute("SELECT id, persona, title, timestamp FROM history ORDER BY id DESC LIMIT 5")
rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()
