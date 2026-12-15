import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, g
)

app = Flask(
    __name__,
    template_folder="app/templates",
    static_folder="app/static"
)
app.secret_key = "quest-manager-local-key"

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "instance" / "quests.db"



@app.template_filter("datetimeformat")
def datetimeformat(value):
    if not value:
        return ""
    return datetime.fromisoformat(value).strftime("%d.%m.%Y %H:%M")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.route("/")
def index():
    db = get_db()

    stats = {
        "quests": db.execute(
            "SELECT COUNT(*) FROM quests WHERE is_active = 1"
        ).fetchone()[0],
        "employees": db.execute(
            "SELECT COUNT(*) FROM employees WHERE is_active = 1"
        ).fetchone()[0],
        "bookings": db.execute("""
            SELECT COUNT(*) FROM bookings
            WHERE booking_status IN ('pending', 'confirmed')
        """).fetchone()[0],
        "customers": db.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0],
    }

    upcoming_slots = db.execute("""
        SELECT ts.id, ts.start_at, ts.end_at,
               q.name AS quest_name,
               b.id AS booking_id,
               c.full_name AS customer_name
        FROM time_slots ts
        JOIN quests q ON q.id = ts.quest_id
        LEFT JOIN bookings b
            ON b.slot_id = ts.id
            AND b.booking_status IN ('pending', 'confirmed', 'completed')
        LEFT JOIN customers c ON c.id = b.customer_id
        WHERE ts.is_active = 1
          AND datetime(ts.start_at) >= datetime('now', 'localtime')
        ORDER BY ts.start_at
        LIMIT 10
    """).fetchall()

    recent_bookings = db.execute("""
        SELECT b.id, b.booking_status, b.payment_status,
               b.final_price, b.participants_count,
               c.full_name AS customer_name,
               q.name AS quest_name, ts.start_at
        FROM bookings b
        JOIN customers c ON c.id = b.customer_id
        JOIN time_slots ts ON ts.id = b.slot_id
        JOIN quests q ON q.id = ts.quest_id
        ORDER BY b.created_at DESC
        LIMIT 5
    """).fetchall()

    return render_template(
        "index.html",
        stats=stats,
        upcoming_slots=upcoming_slots,
        recent_bookings=recent_bookings
    )


@app.route("/quests")
def quests():
    db = get_db()
    quest_list = db.execute("""
        SELECT id, name, description, duration_minutes,
               base_price, is_active
        FROM quests
        ORDER BY name
    """).fetchall()

    return render_template("quests.html", quests=quest_list)


@app.route("/bookings", methods=["GET", "POST"])
def bookings():
    db = get_db()

    if request.method == "POST":
        slot_id = request.form.get("slot_id", type=int)
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        participants = request.form.get("participants", type=int)
        source = request.form.get("source", "")
        payment_method = request.form.get("payment_method", "")

        if not all([slot_id, full_name, phone, participants]):
            flash("Заполните все обязательные поля.", "error")
            return redirect(url_for("bookings"))

        if participants < 1:
            flash("Количество участников должно быть больше нуля.", "error")
            return redirect(url_for("bookings"))

        if source not in ("website", "phone", "onsite"):
            flash("Выбран неизвестный источник бронирования.", "error")
            return redirect(url_for("bookings"))

        if payment_method not in ("", "cash", "card", "online"):
            flash("Выбран неизвестный способ оплаты.", "error")
            return redirect(url_for("bookings"))

        try:
            with db:
                slot = db.execute("""
                    SELECT ts.id, ts.start_at, ts.is_active,
                           q.base_price
                    FROM time_slots ts
                    JOIN quests q ON q.id = ts.quest_id
                    WHERE ts.id = ?
                      AND ts.is_active = 1
                      AND datetime(ts.start_at) >=
                          datetime('now', 'localtime')
                      AND q.is_active = 1
                """, (slot_id,)).fetchone()

                if slot is None:
                    raise ValueError("Выбранный слот недоступен.")

                occupied = db.execute("""
                    SELECT id FROM bookings
                    WHERE slot_id = ?
                      AND booking_status IN ('pending', 'confirmed')
                """, (slot_id,)).fetchone()

                if occupied:
                    raise ValueError("Этот слот уже забронирован.")

                customer = db.execute("""
                    SELECT id FROM customers WHERE phone = ?
                """, (phone,)).fetchone()

                if customer:
                    customer_id = customer["id"]
                    db.execute("""
                        UPDATE customers
                        SET full_name = ?, email = ?
                        WHERE id = ?
                    """, (full_name, email or None, customer_id))
                else:
                    cursor = db.execute("""
                        INSERT INTO customers (full_name, phone, email)
                        VALUES (?, ?, ?)
                    """, (full_name, phone, email or None))
                    customer_id = cursor.lastrowid

                price = slot["base_price"]
                payment_status = (
                    "paid" if payment_method else "unpaid"
                )

                cursor = db.execute("""
                    INSERT INTO bookings (
                        slot_id, customer_id, participants_count,
                        booking_source, base_price, final_price,
                        booking_status, payment_status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, 'confirmed', ?)
                """, (
                    slot_id, customer_id, participants,
                    source, price, price, payment_status
                ))

                booking_id = cursor.lastrowid

                if payment_method:
                    db.execute("""
                        INSERT INTO payments (
                            booking_id, amount, payment_method
                        )
                        VALUES (?, ?, ?)
                    """, (booking_id, price, payment_method))

            flash("Бронирование успешно создано!", "success")

        except ValueError as error:
            flash(str(error), "error")
        except sqlite3.IntegrityError:
            flash(
                "Не удалось создать бронирование. "
                "Возможно, слот уже занят.",
                "error"
            )

        return redirect(url_for("bookings"))

    booking_list = db.execute("""
        SELECT b.id, b.participants_count, b.booking_source,
               b.base_price, b.final_price,
               b.booking_status, b.payment_status,
               c.full_name AS customer_name,
               c.phone AS customer_phone,
               q.name AS quest_name,
               ts.start_at
        FROM bookings b
        JOIN customers c ON c.id = b.customer_id
        JOIN time_slots ts ON ts.id = b.slot_id
        JOIN quests q ON q.id = ts.quest_id
        ORDER BY ts.start_at DESC
    """).fetchall()

    free_slots = db.execute("""
        SELECT ts.id, ts.start_at, q.name AS quest_name,
               q.base_price
        FROM time_slots ts
        JOIN quests q ON q.id = ts.quest_id
        WHERE ts.is_active = 1
          AND q.is_active = 1
          AND datetime(ts.start_at) >= datetime('now', 'localtime')
          AND NOT EXISTS (
              SELECT 1 FROM bookings b
              WHERE b.slot_id = ts.id
                AND b.booking_status IN ('pending', 'confirmed')
          )
        ORDER BY ts.start_at
    """).fetchall()

    return render_template(
        "bookings.html",
        bookings=booking_list,
        free_slots=free_slots
    )


@app.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
def cancel_booking(booking_id):
    db = get_db()

    with db:
        cursor = db.execute("""
            UPDATE bookings
            SET booking_status = 'cancelled'
            WHERE id = ?
              AND booking_status IN ('pending', 'confirmed')
              AND started_at IS NULL
        """, (booking_id,))

    if cursor.rowcount:
        flash("Бронирование отменено. Слот снова свободен.", "success")
    else:
        flash("Бронирование не найдено или уже неактивно.", "error")

    return redirect(url_for("bookings"))







@app.route("/bookings/<int:booking_id>/pay", methods=["POST"])
def pay_booking(booking_id):
    db = get_db()
    payment_method = request.form.get("payment_method", "")

    if payment_method not in ("cash", "card", "online"):
        flash("Выбран неизвестный способ оплаты.", "error")
        return redirect(url_for("bookings"))

    try:
        with db:
            booking = db.execute("""
                SELECT id, final_price, booking_status,
                       payment_status, started_at
                FROM bookings
                WHERE id = ?
            """, (booking_id,)).fetchone()

            if booking is None:
                raise ValueError("Бронирование не найдено.")

            if booking["booking_status"] not in ("pending", "confirmed"):
                raise ValueError(
                    "Нельзя оплатить неактивное бронирование."
                )

            if booking["payment_status"] == "paid":
                raise ValueError("Это бронирование уже оплачено.")

            if booking["started_at"] is not None:
                raise ValueError(
                    "Нельзя принять оплату после начала квеста."
                )

            db.execute("""
                INSERT INTO payments (
                    booking_id, amount, payment_method
                )
                VALUES (?, ?, ?)
            """, (
                booking_id,
                booking["final_price"],
                payment_method
            ))

            db.execute("""
                UPDATE bookings
                SET payment_status = 'paid'
                WHERE id = ?
                  AND payment_status = 'unpaid'
                  AND booking_status IN ('pending', 'confirmed')
                  AND started_at IS NULL
            """, (booking_id,))

        flash("Оплата успешно принята!", "success")

    except ValueError as error:
        flash(str(error), "error")

    return redirect(url_for("bookings"))

@app.route("/operations")
def operations():
    db = get_db()

    employees = db.execute("""
        SELECT e.id, e.full_name, r.name AS role_name
        FROM employees e
        JOIN roles r ON r.id = e.role_id
        WHERE e.is_active = 1
          AND r.name IN ('Оператор', 'Старший оператор')
        ORDER BY e.full_name
    """).fetchall()

    active_bookings = db.execute("""
        SELECT b.id, b.started_at, b.participants_count,
               b.payment_status, c.full_name AS customer_name,
               q.name AS quest_name, ts.start_at, ts.end_at,
               GROUP_CONCAT(e.full_name, ', ') AS operator_names
        FROM bookings b
        JOIN customers c ON c.id = b.customer_id
        JOIN time_slots ts ON ts.id = b.slot_id
        JOIN quests q ON q.id = ts.quest_id
        LEFT JOIN booking_operators bo ON bo.booking_id = b.id
        LEFT JOIN employees e ON e.id = bo.employee_id
        WHERE b.booking_status = 'confirmed'
        GROUP BY b.id
        ORDER BY ts.start_at
    """).fetchall()

    completed_bookings = db.execute("""
        SELECT b.id, b.started_at, b.completed_at,
               b.actual_duration_minutes, b.participants_count,
               c.full_name AS customer_name,
               q.name AS quest_name, ts.start_at,
               GROUP_CONCAT(e.full_name, ', ') AS operator_names
        FROM bookings b
        JOIN customers c ON c.id = b.customer_id
        JOIN time_slots ts ON ts.id = b.slot_id
        JOIN quests q ON q.id = ts.quest_id
        LEFT JOIN booking_operators bo ON bo.booking_id = b.id
        LEFT JOIN employees e ON e.id = bo.employee_id
        WHERE b.booking_status = 'completed'
        GROUP BY b.id
        ORDER BY b.completed_at DESC
        LIMIT 50
    """).fetchall()

    return render_template(
        "operations.html",
        employees=employees,
        active_bookings=active_bookings,
        completed_bookings=completed_bookings
    )


@app.route("/operations/<int:booking_id>/assign", methods=["POST"])
def assign_operators(booking_id):
    db = get_db()
    raw_ids = request.form.getlist("employee_ids")

    try:
        employee_ids = sorted(set(int(value) for value in raw_ids))
    except ValueError:
        flash("Некорректный список операторов.", "error")
        return redirect(url_for("operations"))

    if not employee_ids:
        flash("Выберите хотя бы одного оператора.", "error")
        return redirect(url_for("operations"))

    placeholders = ",".join("?" for _ in employee_ids)

    with db:
        booking = db.execute("""
            SELECT id FROM bookings
            WHERE id = ?
              AND booking_status = 'confirmed'
              AND started_at IS NULL
        """, (booking_id,)).fetchone()

        if booking is None:
            flash("Бронирование не найдено или игра уже началась.", "error")
            return redirect(url_for("operations"))

        valid_employees = db.execute(f"""
            SELECT e.id
            FROM employees e
            JOIN roles r ON r.id = e.role_id
            WHERE e.is_active = 1
              AND r.name IN ('Оператор', 'Старший оператор')
              AND e.id IN ({placeholders})
        """, employee_ids).fetchall()

        if len(valid_employees) != len(employee_ids):
            flash("Выбран недействующий сотрудник или сотрудник не является оператором.", "error")
            return redirect(url_for("operations"))

        db.execute(
            "DELETE FROM booking_operators WHERE booking_id = ?",
            (booking_id,)
        )

        db.executemany("""
            INSERT INTO booking_operators (booking_id, employee_id)
            VALUES (?, ?)
        """, [(booking_id, employee_id) for employee_id in employee_ids])

    flash("Операторы назначены.", "success")
    return redirect(url_for("operations"))


@app.route("/operations/<int:booking_id>/start", methods=["POST"])
def start_quest(booking_id):
    db = get_db()

    with db:
        booking = db.execute("""
            SELECT payment_status
            FROM bookings
            WHERE id = ?
              AND booking_status = 'confirmed'
              AND started_at IS NULL
        """, (booking_id,)).fetchone()

        if booking is None:
            flash("Бронирование не найдено или игра уже началась.", "error")
            return redirect(url_for("operations"))

        if booking["payment_status"] != "paid":
            flash("Невозможно начать квест: бронирование не оплачено.", "error")
            return redirect(url_for("operations"))

        assigned = db.execute("""
            SELECT COUNT(*) FROM booking_operators
            WHERE booking_id = ?
        """, (booking_id,)).fetchone()[0]

        if assigned == 0:
            flash("Сначала назначьте хотя бы одного оператора.", "error")
            return redirect(url_for("operations"))

        cursor = db.execute("""
            UPDATE bookings
            SET started_at = ?
            WHERE id = ?
              AND booking_status = 'confirmed'
              AND payment_status = 'paid'
              AND started_at IS NULL
        """, (datetime.now().isoformat(timespec="seconds"), booking_id))

    if cursor.rowcount:
        flash("Начало игры зафиксировано.", "success")
    else:
        flash("Не удалось начать игру. Проверьте оплату и статус бронирования.", "error")

    return redirect(url_for("operations"))


@app.route("/operations/<int:booking_id>/complete", methods=["POST"])
def complete_quest(booking_id):
    db = get_db()

    booking = db.execute("""
        SELECT started_at
        FROM bookings
        WHERE id = ?
          AND booking_status = 'confirmed'
          AND started_at IS NOT NULL
    """, (booking_id,)).fetchone()

    if booking is None:
        flash("Игра не найдена или ещё не была начата.", "error")
        return redirect(url_for("operations"))

    started_at = datetime.fromisoformat(booking["started_at"])
    completed_at = datetime.now()
    duration = max(
        0,
        int((completed_at - started_at).total_seconds() // 60)
    )

    with db:
        cursor = db.execute("""
            UPDATE bookings
            SET booking_status = 'completed',
                completed_at = ?,
                actual_duration_minutes = ?
            WHERE id = ?
              AND booking_status = 'confirmed'
              AND started_at IS NOT NULL
        """, (
            completed_at.isoformat(timespec="seconds"),
            duration,
            booking_id
        ))

    if cursor.rowcount:
        flash(f"Квест завершён. Фактическая продолжительность: {duration} мин.", "success")
    else:
        flash("Не удалось завершить квест.", "error")

    return redirect(url_for("operations"))


@app.route("/schedule")
def schedule():
    selected_date = request.args.get("date") or datetime.now().date().isoformat()

    try:
        datetime.strptime(selected_date, "%Y-%m-%d")
    except ValueError:
        selected_date = datetime.now().date().isoformat()

    selected_quest_id = request.args.get("quest_id", "")
    db = get_db()

    quests = db.execute(
        "SELECT id, name FROM quests WHERE is_active = 1 ORDER BY name"
    ).fetchall()

    query = """
        SELECT
            ts.id,
            ts.quest_id,
            q.name AS quest_name,
            ts.start_at,
            ts.end_at,
            ts.is_active,
            b.id AS booking_id,
            b.booking_status,
            b.payment_status,
            b.participants_count,
            c.full_name AS customer_name,
            c.phone AS customer_phone
        FROM time_slots AS ts
        JOIN quests AS q ON q.id = ts.quest_id
        LEFT JOIN bookings AS b
            ON b.slot_id = ts.id
            AND b.booking_status IN ('pending', 'confirmed', 'completed')
        LEFT JOIN customers AS c ON c.id = b.customer_id
        WHERE date(ts.start_at) = ?
    """
    params = [selected_date]

    if selected_quest_id:
        query += " AND ts.quest_id = ?"
        params.append(selected_quest_id)

    query += " ORDER BY ts.start_at, q.name"

    slots = db.execute(query, params).fetchall()

    return render_template(
        "schedule.html",
        slots=slots,
        quests=quests,
        selected_date=selected_date,
        selected_quest_id=selected_quest_id
    )


@app.route("/schedule/generate", methods=["POST"])
def generate_schedule():
    db = get_db()

    start_value = request.form.get("start_date", "")
    end_value = request.form.get("end_date", "")

    try:
        start_date = datetime.strptime(start_value, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_value, "%Y-%m-%d").date()
    except ValueError:
        flash("Укажите корректные даты.", "error")
        return redirect(url_for("schedule"))

    today = datetime.now().date()

    if start_date < today:
        flash("Нельзя генерировать расписание задним числом.", "error")
        return redirect(url_for("schedule"))

    if end_date < start_date:
        flash("Конечная дата не может быть раньше начальной.", "error")
        return redirect(url_for("schedule"))

    if (end_date - start_date).days > 89:
        flash("За один раз можно создать расписание максимум на 90 дней.", "error")
        return redirect(url_for("schedule", date=start_value))

    created_count = 0

    try:
        with db:
            current_date = start_date

            while current_date <= end_date:
                weekday = current_date.weekday()
                date_text = current_date.isoformat()

                schedules = db.execute("""
                    SELECT
                        qs.start_time_override,
                        qs.end_time_override,
                        qs.interval_override,
                        st.start_time,
                        st.end_time,
                        st.interval_minutes,
                        q.id AS quest_id,
                        q.duration_minutes
                    FROM quest_schedules qs
                    JOIN schedule_templates st
                        ON st.id = qs.template_id
                    JOIN quests q
                        ON q.id = qs.quest_id
                    WHERE qs.weekday = ?
                      AND q.is_active = 1
                      AND (qs.valid_from IS NULL OR qs.valid_from <= ?)
                      AND (qs.valid_until IS NULL OR qs.valid_until >= ?)
                """, (weekday, date_text, date_text)).fetchall()

                for schedule_item in schedules:
                    opening = (
                        schedule_item["start_time_override"]
                        or schedule_item["start_time"]
                    )
                    closing = (
                        schedule_item["end_time_override"]
                        or schedule_item["end_time"]
                    )
                    interval = (
                        schedule_item["interval_override"]
                        or schedule_item["interval_minutes"]
                    )

                    start_time = datetime.strptime(
                        opening, "%H:%M"
                    ).time()
                    end_time = datetime.strptime(
                        closing, "%H:%M"
                    ).time()

                    if end_time <= start_time or interval <= 0:
                        continue

                    current_start = datetime.combine(
                        current_date, start_time
                    )
                    closing_datetime = datetime.combine(
                        current_date, end_time
                    )

                    while current_start < closing_datetime:
                        current_end = current_start + timedelta(
                            minutes=schedule_item["duration_minutes"]
                        )

                        # Сеанс должен закончиться до закрытия.
                        if current_end > closing_datetime:
                            break

                        cursor = db.execute("""
                            INSERT OR IGNORE INTO time_slots (
                                quest_id, start_at, end_at, is_active
                            )
                            VALUES (?, ?, ?, 1)
                        """, (
                            schedule_item["quest_id"],
                            current_start.isoformat(timespec="minutes"),
                            current_end.isoformat(timespec="minutes")
                        ))

                        created_count += cursor.rowcount

                        current_start += timedelta(minutes=interval)

                current_date += timedelta(days=1)

    except (ValueError, sqlite3.Error) as error:
        flash(f"Ошибка генерации расписания: {error}", "error")
        return redirect(url_for("schedule", date=start_value))

    flash(
        f"Генерация завершена. Создано новых сеансов: {created_count}. "
        "Существующие сеансы сохранены.",
        "success"
    )

    return redirect(url_for("schedule", date=start_value))



if __name__ == "__main__":
    app.run(debug=True)
