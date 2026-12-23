import sys
sys.path.insert(0, ".")
from bmi import bmi, category

assert round(bmi(70, 175), 1) == 22.9
assert category(17) == "недостаточный вес"
assert category(22) == "норма"
assert category(27) == "избыточный вес"
assert category(31) == "ожирение"
try:
    bmi(0, 175)
    raise SystemExit("нет ошибки для веса 0")
except ValueError:
    pass
print("bmi logic OK")

from PySide6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)
from app import BmiWindow
w = BmiWindow()
w.weight.setValue(90)
w.height.setValue(180)
w.calculate()
assert w.result.text() == "ИМТ: 27.8 — избыточный вес", w.result.text()
print("gui OK:", w.result.text())
