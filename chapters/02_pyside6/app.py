"""Трекер расходов: интерфейс на PySide6. Логика — в shared/expenses.py."""
import sys
from pathlib import Path

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDateEdit, QFormLayout, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"


class MainWindow(QMainWindow):
    def __init__(self, ledger: Ledger | None = None, data_file: Path = DATA_FILE):
        super().__init__()
        self.setWindowTitle("Трекер расходов")
        self.resize(680, 480)
        self.ledger = ledger if ledger is not None else Ledger()
        self.data_file = data_file

        # Форма добавления
        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        self.date_edit.setCalendarPopup(True)

        self.amount_edit = QLineEdit()
        self.amount_edit.setPlaceholderText("например, 1 250,50")

        self.category_box = QComboBox()
        self.category_box.addItems(CATEGORIES)

        self.note_edit = QLineEdit()
        self.note_edit.setPlaceholderText("необязательно")

        self.add_button = QPushButton("Добавить")
        self.add_button.clicked.connect(self.add_expense)

        form = QFormLayout()
        form.addRow("Дата:", self.date_edit)
        form.addRow("Сумма:", self.amount_edit)
        form.addRow("Категория:", self.category_box)
        form.addRow("Заметка:", self.note_edit)
        form.addRow(self.add_button)

        # Таблица расходов
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Дата", "Сумма", "Категория", "Заметка"])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Нижняя строка: итог и удаление
        self.total_label = QLabel()
        self.delete_button = QPushButton("Удалить выбранное")
        self.delete_button.clicked.connect(self.delete_selected)

        bottom = QHBoxLayout()
        bottom.addWidget(self.total_label)
        bottom.addStretch()
        bottom.addWidget(self.delete_button)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(self.table)
        layout.addLayout(bottom)

        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)
        self.refresh()

    def add_expense(self):
        try:
            amount = parse_amount(self.amount_edit.text())
            day = self.date_edit.date().toPython()
            self.ledger.add(day, amount, self.category_box.currentText(), self.note_edit.text())
        except ExpenseError as err:
            QMessageBox.warning(self, "Проверьте ввод", str(err))
            return
        self.amount_edit.clear()
        self.note_edit.clear()
        self.amount_edit.setFocus()
        self.refresh()

    def delete_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return
        self.ledger.remove(row)
        self.refresh()

    def refresh(self):
        self.table.setRowCount(len(self.ledger.items))
        for row, e in enumerate(self.ledger.items):
            cells = [e.day.isoformat(), str(e.amount), e.category, e.note]
            for col, text in enumerate(cells):
                item = QTableWidgetItem(text)
                if col == 1:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row, col, item)
        self.total_label.setText(f"Итого: {self.ledger.total()}")

    def closeEvent(self, event):
        self.ledger.save(self.data_file)
        event.accept()


def load_ledger(path: Path) -> Ledger:
    return Ledger.open(path)


def main():
    app = QApplication(sys.argv)
    window = MainWindow(load_ledger(DATA_FILE), DATA_FILE)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
