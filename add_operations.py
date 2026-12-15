from pathlib import Path
import sqlite3
import shutil

root = Path(__file__).resolve().parent
app_file = root / "app.py"
schema_file = root / "app" / "schema.sql"
db_file = root / "instance" / "quests.db"
template_file = root / "app" / "templates" / "operations.html"

app_source = app_file.read_text(encoding="utf-8-sig")
schema_source = schema_file.read_text(encoding="utf-8-sig")

if "def operations():" in app_source:
    raise SystemExit("Раздел проведения квестов уже добавлен. Изменения не внесены.")

marker = '@app.route("/schedule")'
if marker not in app_source:
    raise SystemExit("Не найден маршрут расписания. Изменения не внесены.")

cancel_marker = """WHERE id = ?
              AND booking_status IN ('pending', 'confirmed')"""
if cancel_marker not in app_source:
    raise SystemExit("Не найден запрос отмены бронирования. Изменения не внесены.")

route_code = r'''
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
              AND started_at IS NULL
        """, (datetime.now().isoformat(timespec="seconds"), booking_id))

    if cursor.rowcount:
        flash("Начало игры зафиксировано.", "success")
    else:
        flash("Не удалось начать игру. Проверьте статус бронирования.", "error")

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


'''

# Резервные копии
for file in (app_file, schema_file, db_file):
    backup = file.with_name(file.name + ".before_operations.bak")
    if not backup.exists():
        shutil.copy2(file, backup)

# Добавление поля в схему
schema_marker = "    actual_duration_minutes INTEGER,"
if "started_at TEXT" not in schema_source:
    if schema_marker not in schema_source:
        raise SystemExit("Не найдено место для нового поля в схеме.")
    schema_source = schema_source.replace(
        schema_marker,
        "    started_at TEXT,\n" + schema_marker,
        1
    )

# Запись маршрутов и запрет отмены уже начатой игры
app_source = app_source.replace(
    cancel_marker,
    """WHERE id = ?
              AND booking_status IN ('pending', 'confirmed')
              AND started_at IS NULL""",
    1
)
app_source = app_source.replace(marker, route_code + marker, 1)

# Создание страницы
template = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Проведение квестов — QuestManager</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    <style>
        .operation-card { background: white; padding: 20px; margin-bottom: 16px; border-radius: 12px; box-shadow: 0 3px 12px rgba(20,35,60,.06); }
        .operator-list { display: flex; flex-wrap: wrap; gap: 14px; margin: 14px 0; }
        .operator-list label { display: flex; gap: 6px; align-items: center; }
        .operation-actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }
        .operation-card p { margin: 7px 0; }
        .secondary-button { border: 0; border-radius: 7px; padding: 12px 18px; cursor: pointer; background: #e8edf5; color: #263b65; }
        .success-button { border: 0; border-radius: 7px; padding: 12px 18px; cursor: pointer; background: #187844; color: white; }
        .history { color: #687386; }
    </style>
</head>
<body>
<header class="header">
    <div class="container header-content">
        <h1>QuestManager</h1>
        <nav>
            <a href="{{ url_for('index') }}">Главная</a>
            <a href="{{ url_for('quests') }}">Квесты</a>
            <a href="{{ url_for('bookings') }}">Бронирования</a>
            <a href="{{ url_for('schedule') }}">Расписание</a>
            <a href="{{ url_for('operations') }}">Проведение квестов</a>
        </nav>
    </div>
</header>

<main class="container">
    <section class="page-heading">
        <h2>Проведение квестов</h2>
        <p>Назначение операторов, фиксация начала и завершения игр.</p>
    </section>

    {% with messages = get_flashed_messages(with_categories=true) %}
        {% for category, message in messages %}
            <div class="notice {{ category }}">{{ message }}</div>
        {% endfor %}
    {% endwith %}

    <section class="panel">
        <h2>Предстоящие и текущие игры</h2>
        {% if active_bookings %}
            {% for booking in active_bookings %}
                <article class="operation-card">
                    <h3>{{ booking.quest_name }} — бронирование №{{ booking.id }}</h3>
                    <p><strong>Клиент:</strong> {{ booking.customer_name }}</p>
                    <p><strong>Время сеанса:</strong> {{ booking.start_at|datetimeformat }}</p>
                    <p><strong>Участников:</strong> {{ booking.participants_count }}</p>
                    <p><strong>Операторы:</strong> {{ booking.operator_names or 'Не назначены' }}</p>
                    <p><strong>Оплата:</strong> {{ booking.payment_status }}</p>

                    {% if not booking.started_at %}
                        <form method="POST" action="{{ url_for('assign_operators', booking_id=booking.id) }}">
                            <strong>Назначить операторов:</strong>
                            <div class="operator-list">
                                {% for employee in employees %}
                                    <label>
                                        <input type="checkbox" name="employee_ids" value="{{ employee.id }}"
                                            {% if booking.operator_names and employee.full_name in booking.operator_names %}checked{% endif %}>
                                        {{ employee.full_name }}
                                    </label>
                                {% endfor %}
                            </div>
                            <button class="secondary-button" type="submit">Сохранить назначение</button>
                        </form>
                        <div class="operation-actions">
                            <form method="POST" action="{{ url_for('start_quest', booking_id=booking.id) }}">
                                <button class="primary-button" type="submit">Начать квест</button>
                            </form>
                        </div>
                    {% else %}
                        <p><strong>Начало игры:</strong> {{ booking.started_at|datetimeformat }}</p>
                        <form method="POST" action="{{ url_for('complete_quest', booking_id=booking.id) }}"
                              onsubmit="return confirm('Подтвердить завершение квеста?')">
                            <button class="success-button" type="submit">Завершить квест</button>
                        </form>
                    {% endif %}
                </article>
            {% endfor %}
        {% else %}
            <p class="empty">Сейчас нет активных бронирований.</p>
        {% endif %}
    </section>

    <section class="panel">
        <h2>История завершённых игр</h2>
        {% if completed_bookings %}
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>№</th><th>Квест</th><th>Клиент</th>
                            <th>Плановое время</th><th>Начало</th>
                            <th>Завершение</th><th>Продолжительность</th>
                            <th>Операторы</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for booking in completed_bookings %}
                            <tr>
                                <td>{{ booking.id }}</td>
                                <td>{{ booking.quest_name }}</td>
                                <td>{{ booking.customer_name }}</td>
                                <td>{{ booking.start_at|datetimeformat }}</td>
                                <td>{{ booking.started_at|datetimeformat }}</td>
                                <td>{{ booking.completed_at|datetimeformat }}</td>
                                <td>{{ booking.actual_duration_minutes }} мин.</td>
                                <td>{{ booking.operator_names or 'Не указаны' }}</td>
                            </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        {% else %}
            <p class="empty">Завершённых игр пока нет.</p>
        {% endif %}
    </section>
</main>
</body>
</html>
"""

# Миграция существующей базы без удаления записей
with sqlite3.connect(db_file) as db:
    columns = {
        row[1] for row in db.execute("PRAGMA table_info(bookings)")
    }
    if "started_at" not in columns:
        db.execute("ALTER TABLE bookings ADD COLUMN started_at TEXT")

# Запись файлов только после проверок
schema_file.write_text(schema_source, encoding="utf-8")
app_file.write_text(app_source, encoding="utf-8")
template_file.write_text(template, encoding="utf-8")

print("Изменения внесены.")
print("Добавлено поле bookings.started_at.")
print("Создан раздел /operations.")
print("Резервные копии созданы рядом с исходными файлами.")
