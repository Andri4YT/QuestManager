from pathlib import Path

source = Path("app.py").read_text(encoding="utf-8-sig")
lines = source.splitlines()

print("========== МАРШРУТЫ БРОНИРОВАНИЙ ==========")

for i, line in enumerate(lines):
    if '@app.route("/bookings' in line:
        end = next(
            (j for j in range(i + 1, len(lines))
             if '@app.route(' in lines[j]),
            len(lines)
        )
        print(f"\n--- Строки {i + 1}–{end} ---")
        for j in range(i, end):
            print(f"{j + 1}: {lines[j]}")

print("\n========== ШАБЛОН БРОНИРОВАНИЙ ==========")
template = Path("app/templates/bookings.html").read_text(encoding="utf-8-sig")
print(template)

