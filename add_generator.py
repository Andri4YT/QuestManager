from pathlib import Path
from datetime import datetime, timedelta
import shutil

app_path = Path("app.py")
template_path = Path("app/templates/schedule.html")

app_source = app_path.read_text(encoding="utf-8")
template_source = template_path.read_text(encoding="utf-8")

# Проверяем, не добавляли ли генератор ранее.
if 'def generate_schedule():' in app_source:
    print("Генератор уже существует. Изменения не внесены.")
    raise SystemExit(0)

# Резервные копии
shutil.copy2(app_path, "app.py.before_generator.bak")
shutil.copy2(template_path, "schedule.html.before_generator.bak")

# Добавляем timedelta в импорт
app_source = app_source.replace(
    "from datetime import datetime",
    "from datetime import datetime, timedelta",
    1
)

generator_route = r'''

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

'''

marker = '\n\nif __name__ == "__main__":'

if marker not in app_source:
    raise RuntimeError("Не найден блок запуска Flask.")

app_source = app_source.replace(
    marker,
    generator_route + marker,
    1
)

# Добавляем форму генерации в страницу расписания.
generation_form = """
        <section class="panel">
            <h2>Генерация расписания</h2>
            <p>Создание сеансов по шаблонам и настройкам квестов.</p>

            <form method="POST"
                  action="{{ url_for('generate_schedule') }}"
                  class="schedule-filters">

                <label>
                    Начальная дата:
                    <input type="date" name="start_date"
                           value="{{ selected_date }}" required>
                </label>

                <label>
                    Конечная дата:
                    <input type="date" name="end_date"
                           value="{{ selected_date }}" required>
                </label>

                <button type="submit">
                    Сгенерировать сеансы
                </button>
            </form>

            <p class="empty">
                Существующие сеансы и бронирования не удаляются.
                Максимальный период генерации — 90 дней.
            </p>
        </section>

"""

if "Сгенерировать сеансы" not in template_source:
    marker = '        <section class="panel">\n            <h2>Сеансы на выбранную дату</h2>'

    if marker not in template_source:
        raise RuntimeError("Не найден раздел сеансов в schedule.html.")

    template_source = template_source.replace(
        marker,
        generation_form + marker,
        1
    )

app_path.write_text(app_source, encoding="utf-8")
template_path.write_text(template_source, encoding="utf-8")

print("Генератор расписания добавлен.")
print("Резервные копии созданы.")
