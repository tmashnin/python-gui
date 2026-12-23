"""Запускает тесты всех глав книги и печатает итог.

Главы, библиотека которых не установлена, пропускаются: в отчёте они отмечены словом «пропуск».

Использование:  python run_tests.py
Перед запуском установите зависимости глав (см. README.md).
Для тестов интерфейса нужен экран. Для Qt по умолчанию используется
QT_QPA_PLATFORM=offscreen, чтобы тесты шли и без окружения рабочего стола.
"""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# (папка, файл теста, библиотека). Порядок совпадает с порядком глав.
TESTS = [
    ("shared", "test_expenses.py", None),
    ("chapters/02_pyside6", "test_gui.py", "PySide6"),
    ("chapters/02_pyside6/training_bmi", "test_app.py", "PySide6"),
    ("chapters/03_pyqt6", "test_gui.py", "PyQt6"),
    ("chapters/03_pyqt6/training_shopping", "test_app.py", "PyQt6"),
    ("chapters/04_tkinter", "test_gui.py", "tkinter"),
    ("chapters/04_tkinter/training_countdown", "test_app.py", "tkinter"),
    ("chapters/05_customtkinter", "test_gui.py", "customtkinter"),
    ("chapters/05_customtkinter/training_converter", "test_app.py", "customtkinter"),
    ("chapters/06_wxpython", "test_gui.py", "wx"),
    ("chapters/06_wxpython/training_notepad", "test_app.py", "wx"),
    ("chapters/07_kivy", "test_gui.py", "kivy"),
    ("chapters/07_kivy/training_guess", "test_app.py", "kivy"),
    ("chapters/08_dearpygui", "test_gui.py", "dearpygui"),
    ("chapters/08_dearpygui/training_plot", "test_app.py", "dearpygui"),
    ("chapters/09_freesimplegui", "test_gui.py", "FreeSimpleGUI"),
    ("chapters/09_freesimplegui/training_passgen", "test_app.py", "FreeSimpleGUI"),
    ("chapters/10_flet", "test_gui.py", "flet"),
    ("chapters/10_flet/training_habits", "test_app.py", "flet"),
    ("chapters/11_toga", "test_gui.py", "toga"),
    ("chapters/11_toga/training_tips", "test_app.py", "toga"),
    ("chapters/12_pywebview", "test_gui.py", "webview"),
    ("chapters/12_pywebview/training_multiply", "test_app.py", "webview"),
    ("chapters/14_sravnenie/advisor", "test_app.py", None),
    ("chapters/15_ii", "priemka_logic.py", None),
    ("chapters/15_ii", "priemka_app.py", "PySide6"),
]


def main() -> int:
    env = dict(os.environ)
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    failed, skipped = [], []
    for folder, test_file, library in TESTS:
        if library and importlib.util.find_spec(library) is None:
            skipped.append(folder)
            print(f"{'пропуск':<22} {folder} (не установлена библиотека {library})")
            continue
        result = subprocess.run([sys.executable, test_file], cwd=ROOT / folder, env=env,
                                capture_output=True, text=True)
        status = "OK" if result.returncode == 0 else f"ОШИБКА (код {result.returncode})"
        print(f"{status:<22} {folder}")
        if result.returncode != 0:
            failed.append(folder)
            print(result.stderr.strip()[-800:] or result.stdout.strip()[-800:])
    print()
    print(f"Пройдено: {len(TESTS) - len(failed) - len(skipped)}, "
          f"ошибок: {len(failed)}, пропущено: {len(skipped)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
