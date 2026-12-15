import sqlite3

db = sqlite3.connect("instance/quests.db")

print("========== СТРУКТУРА PAYMENTS ==========")
print(db.execute("""
    SELECT sql
    FROM sqlite_master
    WHERE type = 'table' AND name = 'payments'
""").fetchone()[0])

print("\n========== ИНДЕКСЫ PAYMENTS ==========")
for row in db.execute("""
    SELECT name, sql
    FROM sqlite_master
    WHERE type = 'index' AND tbl_name = 'payments'
"""):
    print(row)

db.close()
