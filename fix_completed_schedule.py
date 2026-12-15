from pathlib import Path
import shutil

root = Path(__file__).resolve().parent

app_path = root / "app.py"
template_path = root / "app" / "templates" / "schedule.html"

app_source = app_path.read_text(encoding="utf-8-sig")
template_source = template_path.read_text(encoding="utf-8-sig")

old_sql = """AND b.booking_status IN ('pending', 'confirmed')"""
new_sql = """AND b.booking_status IN ('pending', 'confirmed', 'completed')"""

if old_sql not in app_source:
    raise SystemExit("Не найден ожидаемый фрагмент SQL в app.py. Изменения не внесены.")

old_status = """                                        {% elif slot.booking_id %}
                                            <span class="status booked">Забронирован</span>
                                        {% else %}"""

new_status = """                                        {% elif slot.booking_status == "completed" %}
                                            <span class="status booked">Завершён</span>
                                        {% elif slot.booking_id %}
                                            <span class="status booked">Забронирован</span>
                                        {% else %}"""

if old_status not in template_source:
    raise SystemExit("Не найден ожидаемый блок статуса в schedule.html. Изменения не внесены.")

shutil.copy2(app_path, root / "app.py.before_completed_schedule.bak")
shutil.copy2(
    template_path,
    root / "app" / "templates" / "schedule.html.before_completed_schedule.bak"
)

app_source = app_source.replace(old_sql, new_sql, 1)
template_source = template_source.replace(old_status, new_status, 1)

app_path.write_text(app_source, encoding="utf-8")
template_path.write_text(template_source, encoding="utf-8")

print("Готово!")
print("Расписание теперь учитывает завершённые бронирования.")
print("Для завершённых квестов добавлен отдельный статус.")
print("Резервные копии исходных файлов созданы.")
