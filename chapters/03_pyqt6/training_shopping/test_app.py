import sys
sys.path.insert(0, ".")
from shopping import ShoppingList

m = ShoppingList()
assert m.add("  Хлеб ") is True
assert m.add("") is False
assert m.add("хлеб") is False          # дубликат без учёта регистра
assert m.add("Молоко") is True
assert m.left() == 2
m.toggle(0)
assert m.left() == 1 and m.items[0]["done"] is True
m.remove(1)
assert [i["name"] for i in m.items] == ["Хлеб"]
print("shopping logic OK")

from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)
from app import ShoppingWindow
w = ShoppingWindow()
w.input.setText("Яйца")
w.add_item()
assert w.list.count() == 1 and w.input.text() == ""
w.input.setText("Сыр")
w.add_item()
assert w.list.count() == 2
assert w.status.text() == "Осталось купить: 2", w.status.text()
w.list.setCurrentRow(1)
w.remove_item()
assert w.list.count() == 1
w.toggle_item(w.list.item(0))
assert w.status.text() == "Осталось купить: 0", w.status.text()
print("gui OK")
