import sqlite3
from datetime import date, datetime, time, timedelta
from pathlib import Path


DB_PATH = Path("instance/quests.db")


def seed_database():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        # Шаблон расписания
        connection.execute("""
            INSERT OR IGNORE INTO schedule_templates
                (name, start_time, end_time, interval_minutes)
            VALUES (?, ?, ?, ?)
        """, ("Стандартный", "10:00", "22:00", 120))

        template_id = connection.execute("""
            SELECT id FROM schedule_templates
            WHERE name = ?
        """, ("Стандартный",)).fetchone()[0]

        # Квесты
        quests = [
            ("Тайна старого особняка",
             "Детективный квест", 60, 3500),
            ("Лаборатория",
             "Научно-фантастический квест", 60, 4000),
            ("Затерянный мир",
             "Приключенческий квест", 90, 4500),
        ]

        for name, description, duration, price in quests:
            connection.execute("""
                INSERT OR IGNORE INTO quests
                    (name, description, duration_minutes, base_price)
                VALUES (?, ?, ?, ?)
            """, (name, description, duration, price))

        quest_rows = connection.execute("""
            SELECT id, name, duration_minutes
            FROM quests
            WHERE name IN (?, ?, ?)
        """, tuple(item[0] for item in quests)).fetchall()

        # Сотрудники
        employees = [
            ("Иванов Иван Иванович", "79000000001", "Кассир"),
            ("Петров Пётр Петрович", "79000000002", "Оператор"),
            ("Сидоров Алексей Сергеевич", "79000000003",
             "Старший оператор"),
            ("Смирнова Анна Олеговна", "79000000004", "Оператор"),
        ]

        for full_name, phone, role_name in employees:
            role_id = connection.execute("""
                SELECT id FROM roles WHERE name = ?
            """, (role_name,)).fetchone()[0]

            connection.execute("""
                INSERT INTO employees (full_name, phone, role_id)
                SELECT ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM employees WHERE phone = ?
                )
            """, (full_name, phone, role_id, phone))

        # Расписания и временные слоты на 7 дней
        today = date.today()

        for quest_id, quest_name, duration in quest_rows:
            for weekday in range(7):
                connection.execute("""
                    INSERT OR IGNORE INTO quest_schedules
                        (quest_id, template_id, weekday)
                    VALUES (?, ?, ?)
                """, (quest_id, template_id, weekday))

            for day_offset in range(7):
                current_date = today + timedelta(days=day_offset)

                for hour in range(10, 22, 2):
                    start = datetime.combine(
                        current_date, time(hour, 0)
                    )
                    end = start + timedelta(minutes=duration)

                    connection.execute("""
                        INSERT OR IGNORE INTO time_slots
                            (quest_id, start_at, end_at)
                        VALUES (?, ?, ?)
                    """, (
                        quest_id,
                        start.isoformat(timespec="minutes"),
                        end.isoformat(timespec="minutes")
                    ))

        # Демонстрационные клиенты
        customers = [
            ("Александр Иванов", "79110000001",
             "ivanov@example.com"),
            ("Мария Петрова", "79110000002",
             "petrova@example.com"),
        ]

        for name, phone, email in customers:
            connection.execute("""
                INSERT INTO customers (full_name, phone, email)
                SELECT ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM customers WHERE phone = ?
                )
            """, (name, phone, email, phone))

        # Одно демонстрационное бронирование
        first_quest_id = quest_rows[0][0]

        slot = connection.execute("""
            SELECT id FROM time_slots
            WHERE quest_id = ?
            ORDER BY start_at
            LIMIT 1
        """, (first_quest_id,)).fetchone()

        customer_id = connection.execute("""
            SELECT id FROM customers
            WHERE phone = ?
        """, ("79110000001",)).fetchone()[0]

        if slot:
            slot_id = slot[0]

            connection.execute("""
                INSERT OR IGNORE INTO bookings (
                    slot_id, customer_id, participants_count,
                    booking_source, base_price, final_price,
                    booking_status, payment_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                slot_id, customer_id, 4,
                "website", 3500, 3500,
                "confirmed", "paid"
            ))

            booking = connection.execute("""
                SELECT id FROM bookings
                WHERE slot_id = ?
                  AND booking_status = 'confirmed'
            """, (slot_id,)).fetchone()

            if booking:
                booking_id = booking[0]

                connection.execute("""
                    INSERT INTO payments
                        (booking_id, amount, payment_method)
                    SELECT ?, ?, ?
                    WHERE NOT EXISTS (
                        SELECT 1 FROM payments
                        WHERE booking_id = ?
                    )
                """, (booking_id, 3500, "online", booking_id))

                operator = connection.execute("""
                    SELECT id FROM employees
                    WHERE phone = ?
                """, ("79000000002",)).fetchone()

                if operator:
                    connection.execute("""
                        INSERT OR IGNORE INTO booking_operators
                            (booking_id, employee_id)
                        VALUES (?, ?)
                    """, (booking_id, operator[0]))

    print("Тестовые данные успешно добавлены!")


if __name__ == "__main__":
    seed_database()
