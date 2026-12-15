from pathlib import Path
import shutil
import py_compile

app_path = Path("app.py")
template_path = Path("app/templates/bookings.html")

app_code = app_path.read_text(encoding="utf-8-sig")
template = template_path.read_text(encoding="utf-8-sig")

# Резервные копии
shutil.copy2(app_path, "app.py.before_payment_feature.bak")
shutil.copy2(
    template_path,
    "app/templates/bookings.html.before_payment_feature.bak"
)

# Новый маршрут приёма оплаты
payment_route = '''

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
'''

cancel_marker = '@app.route("/bookings/<int:booking_id>/cancel", methods=["POST"])'

if cancel_marker not in app_code:
    raise RuntimeError("Не найден маршрут отмены бронирования.")

cancel_position = app_code.index(cancel_marker)
next_route_position = app_code.find(
    '@app.route(',
    cancel_position + len(cancel_marker)
)

if next_route_position == -1:
    app_code = app_code.rstrip() + payment_route + "\n"
else:
    app_code = (
        app_code[:next_route_position]
        + payment_route
        + "\n"
        + app_code[next_route_position:]
    )

# Обновляем блок действий в таблице бронирований
old_block = '''                                    <td>
                                        {% if booking.booking_status in ('pending', 'confirmed') %}
                                            <form method="POST"
                                                  action="{{ url_for('cancel_booking', booking_id=booking.id) }}"
                                                  onsubmit="return confirm('Отменить бронирование?')">
                                                <button class="cancel-button"
                                                        type="submit">
                                                    Отменить
                                                </button>
                                            </form>
                                        {% else %}
                                            —
                                        {% endif %}
                                    </td>'''

new_block = '''                                    <td>
                                        {% if booking.booking_status in ('pending', 'confirmed') %}
                                            {% if booking.payment_status == 'unpaid' %}
                                                <form method="POST"
                                                      action="{{ url_for('pay_booking', booking_id=booking.id) }}">
                                                    <select name="payment_method" required>
                                                        <option value="cash">Наличные</option>
                                                        <option value="card">Карта</option>
                                                        <option value="online">Онлайн</option>
                                                    </select>
                                                    <button class="primary-button" type="submit">
                                                        Принять оплату
                                                    </button>
                                                </form>
                                            {% endif %}

                                            {% if booking.started_at is not defined or not booking.started_at %}
                                                <form method="POST"
                                                      action="{{ url_for('cancel_booking', booking_id=booking.id) }}"
                                                      onsubmit="return confirm('Отменить бронирование?')">
                                                    <button class="cancel-button" type="submit">
                                                        Отменить
                                                    </button>
                                                </form>
                                            {% endif %}
                                        {% else %}
                                            —
                                        {% endif %}
                                    </td>'''

if old_block not in template:
    raise RuntimeError(
        "Не найден ожидаемый блок действий в bookings.html. "
        "Изменения не будут записаны."
    )

template = template.replace(old_block, new_block, 1)

# Для шаблона добавляем started_at в список бронирований
if "b.started_at" not in app_code:
    select_marker = "b.booking_status, b.payment_status,"
    if select_marker not in app_code:
        raise RuntimeError("Не найден SELECT списка бронирований.")
    app_code = app_code.replace(
        select_marker,
        "b.booking_status, b.payment_status, b.started_at,",
        1
    )

app_path.write_text(app_code, encoding="utf-8")
template_path.write_text(template, encoding="utf-8")

# Проверка синтаксиса
py_compile.compile("app.py", doraise=True)

print("Изменения внесены.")
print("Резервные копии созданы.")
print("Синтаксис app.py корректен.")
