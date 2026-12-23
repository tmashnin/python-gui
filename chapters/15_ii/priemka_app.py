"""Приёмка app.py: проверяет окно так, как им пользуется человек.

Использование:  python priemka_app.py [ПАПКА]
По умолчанию проверяется папка okno (в папке лежат app.py и logic.py)
"""
import os
import sys
import tempfile
import traceback
from decimal import Decimal
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FOLDER = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "okno")
sys.path.insert(0, str(FOLDER.resolve()))
from PySide6.QtWidgets import QApplication  # noqa: E402

errors = []  # PySide6 печатает исключения из обработчиков, но не останавливает программу
sys.excepthook = lambda *info: errors.append("".join(traceback.format_exception(*info)).strip())

import app as program  # noqa: E402
import logic  # noqa: E402

qt = QApplication(sys.argv[:1])
path = Path(tempfile.mkdtemp()) / "expenses.json"
results = []


def check(title, ok, detail=""):
    if errors:
        ok, detail = False, errors[-1].splitlines()[-1]
        errors.clear()
    results.append(ok)
    print(f"{'да ' if ok else 'НЕТ'}  {title}" + (f": {detail}" if not ok and detail else ""))


def add(amount, note=""):
    window.amount_edit.setText(amount)
    window.note_edit.setText(note)
    window.add_button.click()


def digits(text):
    return "".join(c for c in text.replace(",", ".") if c.isdigit() or c == ".").strip(".")


try:
    window = program.MainWindow(path)
    window.show()
except Exception as err:
    sys.exit(f"НЕТ  окно не открылось: {type(err).__name__}: {err}\n\nПройдено 0 из 13")
for name, method in (("amount_edit", "setText"), ("note_edit", "setText"), ("error_label", "text")):
    if not hasattr(getattr(window, name, None), method):
        sys.exit(f"НЕТ  у окна нет поля {name} с методом {method}\n\nПройдено 0 из 13")
check("окно открылось, таблица пустая", window.table.rowCount() == 0)
add("1 250,50", "обед")
check("«1 250,50» добавлено одной строкой", window.table.rowCount() == 1)
check("после удачи ошибки нет", window.error_label.text() == "", window.error_label.text())
check("итог 1250.50 на экране", digits(window.total_label.text()) in ("1250.50", "1250.5"), window.total_label.text())
check("файл записан сразу", path.exists() and logic.Ledger.open(path).total() == Decimal("1250.50"))
add("abc")
check("ошибка видна в окне", window.error_label.text() != "")
check("неверная сумма не добавлена", window.table.rowCount() == 1)
add("0,10", "спички")
check("после исправления ошибка исчезла", window.error_label.text() == "", window.error_label.text())
window.table.clearSelection()
window.table.setCurrentCell(-1, -1)
window.delete_button.click()
check("«Удалить» без выбора ничего не ломает", window.table.rowCount() == 2)
window.table.selectRow(0)
window.delete_button.click()
left = [e.note for e in window.ledger.items] if hasattr(window, "ledger") else [e.note for e in logic.Ledger.open(path).items]
check("удалена выбранная строка", left == ["спички"], str(left))
check("удаление записано в файл", [e.note for e in logic.Ledger.open(path).items] == ["спички"])
again = program.MainWindow(path)
check("после перезапуска записи на месте", again.table.rowCount() == 1)
check("таблицу нельзя править", window.table.editTriggers() == window.table.EditTrigger.NoEditTriggers)

print(f"\nПройдено {sum(results)} из {len(results)}")
sys.exit(0 if all(results) else 1)
