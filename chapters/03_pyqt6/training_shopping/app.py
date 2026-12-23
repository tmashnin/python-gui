import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem, QLabel,
)
from shopping import ShoppingList


class ShoppingWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Список покупок")
        self.model = ShoppingList()

        self.input = QLineEdit()
        self.input.setPlaceholderText("Что купить? Enter — добавить")
        self.input.returnPressed.connect(self.add_item)
        add_button = QPushButton("Добавить")
        add_button.clicked.connect(self.add_item)

        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(self.toggle_item)  # двойной клик — отметить

        remove_button = QPushButton("Удалить выбранное")
        remove_button.clicked.connect(self.remove_item)

        self.status = QLabel("")

        top = QHBoxLayout()
        top.addWidget(self.input)
        top.addWidget(add_button)

        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.list)
        layout.addWidget(remove_button)
        layout.addWidget(self.status)
        self.refresh()

    def refresh(self):
        """Перерисовывает список по данным модели."""
        self.list.clear()
        for item in self.model.items:
            row = QListWidgetItem(item["name"])
            font = row.font()
            font.setStrikeOut(item["done"])  # зачёркиваем купленное
            row.setFont(font)
            self.list.addItem(row)
        self.status.setText(f"Осталось купить: {self.model.left()}")

    def add_item(self):
        if self.model.add(self.input.text()):
            self.input.clear()
            self.refresh()

    def toggle_item(self, row_item):
        self.model.toggle(self.list.row(row_item))
        self.refresh()

    def remove_item(self):
        row = self.list.currentRow()
        if row >= 0:
            self.model.remove(row)
            self.refresh()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ShoppingWindow()
    window.resize(360, 380)
    window.show()
    sys.exit(app.exec())
