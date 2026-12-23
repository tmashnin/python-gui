# tracker/app.py

```python
import sys
from datetime import date
from decimal import Decimal
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QDoubleSpinBox,
    QComboBox,
    QTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QLabel,
    QDateEdit,
)
from PySide6.QtCore import Qt, QDate

from logic import parse_amount, Expense, Ledger


class MainWindow(QMainWindow):
    def __init__(self, path: str):
        super().__init__()
        self.path = path
        self.ledger = Ledger.open(path)

        self.setWindowTitle("Трекер расходов")

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        # --- Форма ввода ---
        form = QHBoxLayout()

        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setDisplayFormat("dd.MM.yyyy")
        self.amount_edit = QLineEdit()
        self.amount_edit.setPlaceholderText("Сумма")
        self.category_box = QComboBox()
        self.category_box.addItems(
            ["Еда", "Транспорт", "Жилье", "Работа", "Здоровье", "Другое"]
        )
        self.note_edit = QLineEdit()
        self.note_edit.setPlaceholderText("Заметка")
        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: red;")

        form.addWidget(QLabel("Дата:"))
        form.addWidget(self.date_edit, 1)
        form.addWidget(QLabel("Сумма:"))
        form.addWidget(self.amount_edit, 1)
        form.addWidget(QLabel("Категория:"))
        form.addWidget(self.category_box, 1)
        form.addWidget(QLabel("Заметка:"))
        form.addWidget(self.note_edit, 1)
        form.addWidget(QLabel(""), 1)
        form.addWidget(self.error_label)

        root.addLayout(form)

        # --- Таблица ---
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Дата", "Сумма", "Категория", "Заметка"])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self.table)

        # --- Итог ---
        total_layout = QHBoxLayout()
        self.total_label = QLabel("Итого: 0 ₽")
        self.total_label.setStyleSheet("font-weight: bold;")
        total_layout.addWidget(self.total_label)
        total_layout.addStretch()
        root.addLayout(total_layout)

        # --- Кнопки ---
        btn_layout = QHBoxLayout()
        self.add_button = QPushButton("Добавить")
        self.delete_button = QPushButton("Удалить")
        btn_layout.addWidget(self.add_button)
        btn_layout.addWidget(self.delete_button)
        root.addLayout(btn_layout)

        # --- Сигналы ---
        self.add_button.clicked.connect(self._on_add)
        self.delete_button.clicked.connect(self._on_delete)
        self.ledger.items_changed.connect(self._refresh)
        self.amount_edit.textChanged.connect(self._refresh)
        self._refresh()

    # ── helpers ──────────────────────────────────────────────────────

    @staticmethod
    def _parse_date(text: str) -> date:
        try:
            d, m, y = map(int, text.strip().split("."))
            return date(y, m, d)
        except Exception:
            raise ValueError("Неверный формат даты. Используйте ДД.ММ.ГГГГ")

    # ── slots ────────────────────────────────────────────────────────

    def _on_add(self):
        self.error_label.setText("")
        day_str = self.date_edit.date().toString("dd.MM.yyyy")
        amount_str = self.amount_edit.text().strip()
        try:
            day = self._parse_date(day_str)
            amount = parse_amount(amount_str)
        except ValueError as e:
            self.error_label.setText(str(e))
            return

        category = self.category_box.currentText()
        note = self.note_edit.text().strip()

        self.ledger.add(day, amount, category, note)
        self.ledger.save(self.path)
        self._refresh()
        self.error_label.setText("")

    def _on_delete(self):
        sel = self.table.currentRow()
        if sel < 0:
            return
        self.ledger.remove(sel)
        self.ledger.save(self.path)
        self._refresh()

    # ── refresh ──────────────────────────────────────────────────────

    def _refresh(self):
        self._populate_table()
        self._update_total()

    def _populate_table(self):
        self.table.setRowCount(0)
        for i, item in enumerate(self.ledger.items):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(item.day.strftime("%d.%m.%Y")))
            self.table.setItem(
                i, 1, QTableWidgetItem(f"{item.amount:.2f} ₽")
            )
            self.table.setItem(i, 2, QTableWidgetItem(item.category))
            self.table.setItem(i, 3, QTableWidgetItem(item.note or ""))

    def _update_total(self):
        total = self.ledger.total()
        self.total_label.setText(f"Итого: {total:.2f} ₽")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow("expenses.json")
    win.show()
    sys.exit(app.exec())
```