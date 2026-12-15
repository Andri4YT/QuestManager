import sqlite3

connection = sqlite3.connect("instance/quests.db")

for table in ("bookings", "payments", "time_slots"):
    print(f"\n========== SQL: {table} ==========")
    result = connection.execute("""
        SELECT sql
        FROM sqlite_master
        WHERE type = 'table' AND name = ?
    """, (table,)).fetchone()
    print(result[0] if result else "Таблица не найдена")

print("\n========== СУЩЕСТВУЮЩИЕ СТАТУСЫ ==========")
print("Бронирования:", connection.execute(
    "SELECT DISTINCT booking_status FROM bookings"
).fetchall())
print("Оплаты:", connection.execute(
    "SELECT DISTINCT payment_status FROM bookings"
).fetchall())

connection.close()
