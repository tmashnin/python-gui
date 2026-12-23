import sys
sys.path.insert(0, ".")
from habits import HabitTracker, DAYS

t = HabitTracker()
assert t.add("  Зарядка ") is True
assert t.add("зарядка") is True        # регистр важен: это другая строка
assert t.add("") is False
assert t.add("Зарядка ") is False      # совпадает точно после strip
t.toggle("Зарядка", 0)
t.toggle("Зарядка", 2)
assert t.progress("Зарядка") == 2 / 7
t.toggle("Зарядка", 0)                 # повторное нажатие снимает отметку
assert t.progress("Зарядка") == 1 / 7
try:
    t.toggle("Зарядка", 7)
    raise SystemExit("нет ошибки для дня 7")
except IndexError:
    pass
assert len(DAYS) == 7
print("habits logic OK")

from app import build

class Win: width = None; height = None
class FakePage:
    def __init__(self): self.title = ""; self.window = Win(); self.controls = []; self.updates = 0
    def add(self, *c): self.controls.extend(c)
    def update(self): self.updates += 1

page = FakePage()
h = build(page)
h["name_field"].value = "Чтение"
h["add_habit"]()
assert list(h["tracker"].habits) == ["Чтение"]
assert len(h["habits_column"].controls) == 1
assert h["name_field"].value == ""

h["toggle"]("Чтение", 1)(None)          # имитируем нажатие флажка «Вт»
assert h["tracker"].habits["Чтение"][1] is True
assert h["tracker"].progress("Чтение") == 1 / 7

h["name_field"].value = "Чтение"        # повтор названия
h["add_habit"]()
assert h["message"].value == "Введите новое название"

h["remove"]("Чтение")(None)
assert h["tracker"].habits == {} and len(h["habits_column"].controls) == 0
print("habits gui logic OK")
