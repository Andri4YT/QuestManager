from pathlib import Path
import re

# Полноценный самостоятельный шаблон расписания
template = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Расписание квестов</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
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
            </nav>
        </div>
    </header>

    <main class="container">
        <section class="page-heading">
            <h2>Расписание квестов</h2>
            <p>Просмотр свободных и занятых временных слотов</p>
        </section>

        <section class="panel">
            <form method="GET" action="{{ url_for('schedule') }}" class="schedule-filters">
                <label>
                    Дата:
                    <input type="date" name="date" value="{{ selected_date }}">
                </label>

                <label>
                    Квест:
                    <select name="quest_id">
                        <option value="">Все квесты</option>
                        {% for quest in quests %}
                            <option value="{{ quest.id }}"
                                {% if selected_quest_id|string == quest.id|string %}selected{% endif %}>
                                {{ quest.name }}
                            </option>
                        {% endfor %}
                    </select>
                </label>

                <button type="submit">Показать</button>
            </form>
        </section>

        <section class="panel">
            <h2>Сеансы на выбранную дату</h2>

            {% if slots %}
                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>Время</th>
                                <th>Квест</th>
                                <th>Статус</th>
                                <th>Клиент</th>
                                <th>Участники</th>
                                <th>Оплата</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for slot in slots %}
                                <tr>
                                    <td>{{ slot.start_at|datetimeformat }} – {{ slot.end_at[11:16] }}</td>
                                    <td>{{ slot.quest_name }}</td>
                                    <td>
                                        {% if not slot.is_active %}
                                            <span class="status">Недоступен</span>
                                        {% elif slot.booking_id %}
                                            <span class="status booked">Забронирован</span>
                                        {% else %}
                                            <span class="status free">Свободен</span>
                                        {% endif %}
                                    </td>
                                    <td>{{ slot.customer_name or "—" }}</td>
                                    <td>{{ slot.participants_count or "—" }}</td>
                                    <td>
                                        {% if slot.booking_id %}
                                            {{ "Оплачено" if slot.payment_status == "paid" else "Не оплачено" }}
                                        {% else %}
                                            —
                                        {% endif %}
                                    </td>
                                </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            {% else %}
                <p class="empty">На выбранную дату слоты не найдены.</p>
            {% endif %}
        </section>
    </main>
</body>
</html>
"""

Path("app/templates/schedule.html").write_text(template, encoding="utf-8")
print("Шаблон schedule.html исправлен.")

# Добавляем навигацию на расписание в остальные страницы
for filename in ["index.html", "quests.html", "bookings.html"]:
    path = Path("app/templates") / filename

    if not path.exists():
        print(f"Файл {filename} не найден, пропускаю.")
        continue

    content = path.read_text(encoding="utf-8")

    if "url_for('schedule')" in content:
        print(f"В {filename} ссылка на расписание уже есть.")
        continue

    nav_pattern = r"<nav>(.*?)</nav>"
    match = re.search(nav_pattern, content, flags=re.DOTALL)

    if not match:
        print(f"В {filename} не найден блок nav, пропускаю.")
        continue

    nav_content = match.group(1)
    nav_content += '\n                <a href="{{ url_for(\'bookings\') }}">Бронирования</a>'
    nav_content += '\n                <a href="{{ url_for(\'schedule\') }}">Расписание</a>'

    content = content[:match.start(1)] + nav_content + content[match.end(1):]
    path.write_text(content, encoding="utf-8")
    print(f"Навигация обновлена: {filename}")

print("Исправление завершено.")
