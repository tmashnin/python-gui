import sys
sys.path.insert(0, ".")
from tips import split_bill

s = split_bill(1000, 10, 2)
assert (s.tip, s.total, s.per_person) == (100.0, 1100.0, 550.0)
s = split_bill(1000, 10, 3, round_up=True)
assert s.per_person == 367.0           # 366.67 округляется вверх
s = split_bill(0, 15, 1)
assert (s.tip, s.total) == (0.0, 0.0)
for args in [(-1, 10, 1), (100, 101, 1), (100, 10, 0)]:
    try:
        split_bill(*args)
        raise SystemExit(f"нет ошибки для {args}")
    except ValueError:
        pass
print("tips logic OK")

from app import TipsApp
app = TipsApp("Tips", "org.example.tips")
app.startup()
app.bill.value = 2000
app.people.value = 4
app.percent.value = 15
app.round_up.value = False
app.update(None)
assert app.percent_label.text == "Чаевые: 15%"
assert "Чаевые: 300.00 ₽" in app.result.text, app.result.text
assert "На человека: 575.00 ₽" in app.result.text, app.result.text
# Поле ограничено минимумом 1: ноль виджет сам заменяет на 1
app.people.value = 0
assert int(app.people.value) == 1
app.update(None)
assert "На человека: 2300.00 ₽" in app.result.text, app.result.text
print("tips gui OK")
