from pathlib import Path
import shutil

path = Path("app.py")
source = path.read_text(encoding="utf-8-sig")

start_marker = '@app.route("/operations/<int:booking_id>/start", methods=["POST"])'
end_marker = '@app.route("/operations/<int:booking_id>/complete", methods=["POST"])'

start = source.find(start_marker)
end = source.find(end_marker, start + 1)

if start == -1 or end == -1:
    raise SystemExit("Не удалось найти границы функции start_quest().")

new_function = '''@app.route("/operations/<int:booking_id>/start", methods=["POST"])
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


'''

backup = Path("app.py.before_payment_check.bak")
shutil.copy2(path, backup)

source = source[:start] + new_function + source[end:]
path.write_text(source, encoding="utf-8")

print("Функция start_quest() успешно обновлена.")
print(f"Резервная копия: {backup}")
print("Добавлена серверная проверка оплаты.")
