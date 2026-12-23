"""Собирает трекер расходов из главы 2 через PyInstaller и проверяет собранный файл.

Проверка простая: программа должна работать (не завершиться с ошибкой) в течение
нескольких секунд. Если процесс завершился сам — сборка считается неудачной.
"""
import os
import platform
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP_DIR = HERE.parent / "02_pyside6"        # исходники трекера из главы 2
SHARED_DIR = HERE.parents[1] / "shared"      # общая логика expenses.py
NAME = "expenses_tracker"
SMOKE_SECONDS = 8


def build():
    # --paths: PyInstaller ищет импорты и в папке shared, иначе модуль expenses не попадёт в сборку
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--windowed",
           "--name", NAME, "--paths", str(SHARED_DIR), "app.py"]
    result = subprocess.run(cmd, cwd=APP_DIR, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit("Сборка не удалась:\n" + result.stderr[-2000:])
    exe = APP_DIR / "dist" / NAME / (NAME + (".exe" if platform.system() == "Windows" else ""))
    if not exe.exists():
        raise SystemExit(f"Не найден файл сборки: {exe}")
    return exe


def smoke_test(exe: Path) -> bool:
    """Запускает программу и ждёт SMOKE_SECONDS. Жива — хорошо, упала — плохо."""
    env = dict(os.environ)
    env.setdefault("QT_QPA_PLATFORM", "offscreen")  # без экрана, например на сервере сборки
    try:
        proc = subprocess.run([str(exe)], env=env, capture_output=True, text=True,
                              timeout=SMOKE_SECONDS)
    except subprocess.TimeoutExpired:
        return True                 # не упала за отведённое время: считаем запуском успешным
    print(proc.stderr[-1000:])
    return False


if __name__ == "__main__":
    exe = build()
    print("Сборка создана:", exe)
    ok = smoke_test(exe)
    print("Проверка запуска:", "OK" if ok else "ОШИБКА")
    sys.exit(0 if ok else 1)
