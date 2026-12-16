import sys
import sqlite3
import tempfile
import unittest
from contextlib import closing, contextmanager

from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import app as app_module


class QuestManagerTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_quests.db"

        app_module.DATABASE = self.db_path
        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()

        with closing(sqlite3.connect(self.db_path)) as db:
            schema = (ROOT / "app" / "schema.sql").read_text(
                encoding="utf-8-sig"
            )
            db.executescript(schema)

            db.executemany(
                "INSERT INTO roles (name) VALUES (?)",
                [
                    ("Кассир",),
                    ("Оператор",),
                    ("Старший оператор",),
                    ("Администратор",),
                ],
            )

            db.execute("""
                INSERT INTO quests (
                    name, description, duration_minutes, base_price
                )
                VALUES (?, ?, ?, ?)
            """, (
                "Тестовый квест",
                "Квест для автоматического тестирования",
                60,
                3500,
            ))

            db.execute("""
                INSERT INTO employees (full_name, role_id)
                VALUES (?, ?)
            """, ("Тестовый оператор", 2))

            db.commit()

        self.quest_id = 1
        self.operator_id = 1

    def tearDown(self):
        self.temp_dir.cleanup()

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")

        try:
            with db:
                yield db
        finally:
            db.close()

    def create_slot(self, days_ahead=3, hour=12):
        start = (
            datetime.now() + timedelta(days=days_ahead)
        ).replace(hour=hour, minute=0, second=0, microsecond=0)
        end = start + timedelta(minutes=60)

        with self.connect() as db:
            cursor = db.execute("""
                INSERT INTO time_slots (
                    quest_id, start_at, end_at, is_active
                )
                VALUES (?, ?, ?, 1)
            """, (
                self.quest_id,
                start.isoformat(timespec="minutes"),
                end.isoformat(timespec="minutes"),
            ))
            return cursor.lastrowid

    def create_booking(self, paid=False, assigned=False):
        slot_id = self.create_slot()

        with self.connect() as db:
            cursor = db.execute("""
                INSERT INTO customers (full_name, phone)
                VALUES (?, ?)
            """, ("Тестовый клиент", "79990000001"))
            customer_id = cursor.lastrowid

            cursor = db.execute("""
                INSERT INTO bookings (
                    slot_id, customer_id, participants_count,
                    booking_source, base_price, final_price,
                    booking_status, payment_status
                )
                VALUES (?, ?, 2, 'phone', 3500, 3500, 'confirmed', ?)
            """, (
                slot_id,
                customer_id,
                "paid" if paid else "unpaid",
            ))
            booking_id = cursor.lastrowid

            if paid:
                db.execute("""
                    INSERT INTO payments (
                        booking_id, amount, payment_method
                    )
                    VALUES (?, 3500, 'cash')
                """, (booking_id,))

            if assigned:
                db.execute("""
                    INSERT INTO booking_operators (
                        booking_id, employee_id
                    )
                    VALUES (?, ?)
                """, (booking_id, self.operator_id))

            return booking_id, slot_id

    def booking_data(self, slot_id, **overrides):
        data = {
            "slot_id": str(slot_id),
            "full_name": "Новый клиент",
            "phone": "79991112233",
            "email": "test@example.com",
            "participants": "3",
            "source": "phone",
            "payment_method": "",
        }
        data.update(overrides)
        return data

    def test_main_pages_open(self):
        for url in (
            "/",
            "/quests",
            "/bookings",
            "/schedule",
            "/operations",
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_create_unpaid_booking(self):
        slot_id = self.create_slot()

        response = self.client.post(
            "/bookings",
            data=self.booking_data(slot_id),
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)

        with self.connect() as db:
            booking = db.execute("""
                SELECT booking_status, payment_status
                FROM bookings
            """).fetchone()

            self.assertIsNotNone(booking)
            self.assertEqual(booking["booking_status"], "confirmed")
            self.assertEqual(booking["payment_status"], "unpaid")

    def test_create_paid_booking(self):
        slot_id = self.create_slot()

        self.client.post(
            "/bookings",
            data=self.booking_data(slot_id, payment_method="card"),
        )

        with self.connect() as db:
            booking = db.execute("""
                SELECT id, payment_status FROM bookings
            """).fetchone()

            payment = db.execute("""
                SELECT amount, payment_method
                FROM payments WHERE booking_id = ?
            """, (booking["id"],)).fetchone()

            self.assertEqual(booking["payment_status"], "paid")
            self.assertEqual(payment["amount"], 3500)
            self.assertEqual(payment["payment_method"], "card")

    def test_duplicate_booking_is_rejected(self):
        slot_id = self.create_slot()

        self.client.post(
            "/bookings",
            data=self.booking_data(slot_id),
        )
        self.client.post(
            "/bookings",
            data=self.booking_data(
                slot_id,
                phone="79994445566",
            ),
        )

        with self.connect() as db:
            count = db.execute(
                "SELECT COUNT(*) FROM bookings"
            ).fetchone()[0]

            self.assertEqual(count, 1)

    def test_zero_participants_is_rejected(self):
        slot_id = self.create_slot()

        self.client.post(
            "/bookings",
            data=self.booking_data(slot_id, participants="0"),
        )

        with self.connect() as db:
            count = db.execute(
                "SELECT COUNT(*) FROM bookings"
            ).fetchone()[0]

            self.assertEqual(count, 0)

    def test_payment_and_repeated_payment(self):
        booking_id, _ = self.create_booking()

        self.client.post(
            f"/bookings/{booking_id}/pay",
            data={"payment_method": "cash"},
        )

        self.client.post(
            f"/bookings/{booking_id}/pay",
            data={"payment_method": "card"},
        )

        with self.connect() as db:
            booking = db.execute("""
                SELECT payment_status FROM bookings WHERE id = ?
            """, (booking_id,)).fetchone()

            count = db.execute("""
                SELECT COUNT(*) FROM payments WHERE booking_id = ?
            """, (booking_id,)).fetchone()[0]

            self.assertEqual(booking["payment_status"], "paid")
            self.assertEqual(count, 1)

    def test_cancel_booking_releases_slot(self):
        booking_id, slot_id = self.create_booking()

        self.client.post(
            f"/bookings/{booking_id}/cancel"
        )

        with self.connect() as db:
            status = db.execute("""
                SELECT booking_status FROM bookings WHERE id = ?
            """, (booking_id,)).fetchone()["booking_status"]

            self.assertEqual(status, "cancelled")

        self.client.post(
            "/bookings",
            data=self.booking_data(
                slot_id,
                phone="79995556677",
            ),
        )

        with self.connect() as db:
            count = db.execute("""
                SELECT COUNT(*) FROM bookings WHERE slot_id = ?
            """, (slot_id,)).fetchone()[0]

            self.assertEqual(count, 2)

    def test_assign_operator(self):
        booking_id, _ = self.create_booking(paid=True)

        self.client.post(
            f"/operations/{booking_id}/assign",
            data={"employee_ids": str(self.operator_id)},
        )

        with self.connect() as db:
            count = db.execute("""
                SELECT COUNT(*) FROM booking_operators
                WHERE booking_id = ? AND employee_id = ?
            """, (booking_id, self.operator_id)).fetchone()[0]

            self.assertEqual(count, 1)

    def test_unpaid_booking_cannot_start(self):
        booking_id, _ = self.create_booking(assigned=True)

        self.client.post(
            f"/operations/{booking_id}/start"
        )

        with self.connect() as db:
            started_at = db.execute("""
                SELECT started_at FROM bookings WHERE id = ?
            """, (booking_id,)).fetchone()["started_at"]

            self.assertIsNone(started_at)

    def test_booking_without_operator_cannot_start(self):
        booking_id, _ = self.create_booking(paid=True)

        self.client.post(
            f"/operations/{booking_id}/start"
        )

        with self.connect() as db:
            started_at = db.execute("""
                SELECT started_at FROM bookings WHERE id = ?
            """, (booking_id,)).fetchone()["started_at"]

            self.assertIsNone(started_at)

    def test_paid_booking_with_operator_can_start(self):
        booking_id, _ = self.create_booking(
            paid=True,
            assigned=True,
        )

        self.client.post(
            f"/operations/{booking_id}/start"
        )

        with self.connect() as db:
            started_at = db.execute("""
                SELECT started_at FROM bookings WHERE id = ?
            """, (booking_id,)).fetchone()["started_at"]

            self.assertIsNotNone(started_at)

    def test_complete_started_booking(self):
        booking_id, _ = self.create_booking(
            paid=True,
            assigned=True,
        )

        started_at = (
            datetime.now() - timedelta(minutes=65)
        ).isoformat(timespec="seconds")

        with self.connect() as db:
            db.execute("""
                UPDATE bookings SET started_at = ?
                WHERE id = ?
            """, (started_at, booking_id))

        self.client.post(
            f"/operations/{booking_id}/complete"
        )

        with self.connect() as db:
            booking = db.execute("""
                SELECT booking_status, completed_at,
                       actual_duration_minutes
                FROM bookings WHERE id = ?
            """, (booking_id,)).fetchone()

            self.assertEqual(booking["booking_status"], "completed")
            self.assertIsNotNone(booking["completed_at"])
            self.assertGreaterEqual(
                booking["actual_duration_minutes"], 65
            )

    def test_schedule_generation_and_duplicate_protection(self):
        target_date = datetime.now().date() + timedelta(days=3)
        weekday = target_date.weekday()

        with self.connect() as db:
            db.execute("""
                INSERT INTO schedule_templates (
                    name, start_time, end_time, interval_minutes
                )
                VALUES ('Тестовый шаблон', '10:00', '14:00', 120)
            """)

            db.execute("""
                INSERT INTO quest_schedules (
                    quest_id, template_id, weekday
                )
                VALUES (?, 1, ?)
            """, (self.quest_id, weekday))

        form_data = {
            "start_date": target_date.isoformat(),
            "end_date": target_date.isoformat(),
        }

        self.client.post("/schedule/generate", data=form_data)

        with self.connect() as db:
            first_count = db.execute("""
                SELECT COUNT(*) FROM time_slots WHERE quest_id = ?
            """, (self.quest_id,)).fetchone()[0]

        self.assertGreater(first_count, 0)

        self.client.post("/schedule/generate", data=form_data)

        with self.connect() as db:
            second_count = db.execute("""
                SELECT COUNT(*) FROM time_slots WHERE quest_id = ?
            """, (self.quest_id,)).fetchone()[0]

        self.assertEqual(first_count, second_count)

    def test_schedule_generation_over_90_days_is_rejected(self):
        start_date = datetime.now().date() + timedelta(days=1)
        end_date = start_date + timedelta(days=90)

        self.client.post(
            "/schedule/generate",
            data={
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
            },
        )

        with self.connect() as db:
            count = db.execute(
                "SELECT COUNT(*) FROM time_slots"
            ).fetchone()[0]

            self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
