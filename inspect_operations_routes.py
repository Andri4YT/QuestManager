from pathlib import Path

source = Path("app.py").read_text(encoding="utf-8-sig")

print("========== ВСЕ МАРШРУТЫ OPERATIONS ==========")

for number, line in enumerate(source.splitlines(), 1):
    if "@app.route" in line and "operations" in line:
        print(f"{number}: {line.strip()}")

print("\n========== ФУНКЦИИ ЗАПУСКА ==========")

lines = source.splitlines()

for i, line in enumerate(lines):
    if "def start" in line or "started_at" in line:
        left = max(0, i - 5)
        right = min(len(lines), i + 25)
        print(f"\n--- Строки {left + 1}–{right} ---")
        for j in range(left, right):
            print(f"{j + 1}: {lines[j]}")
