"""Трекер расходов на Toga. Логика — в shared/expenses.py."""
import sys
from datetime import date
from pathlib import Path

import toga
from toga.style import Pack
from toga.style.pack import BOLD, COLUMN, ROW

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"
ERROR_COLOR = "#c0392b"


class TrackerApp(toga.App):
    def __init__(self, *args, ledger=None, data_file=DATA_FILE, **kwargs):
        super().__init__(*args, **kwargs)
        self.ledger = ledger if ledger is not None else Ledger()
        self.data_file = data_file

    def startup(self):
        self.date_input = toga.TextInput(value=date.today().isoformat(),
                                         placeholder="ГГГГ-ММ-ДД", style=Pack(width=200))
        self.amount_input = toga.TextInput(placeholder="1250,50", style=Pack(width=200))
        self.category_input = toga.Selection(items=list(CATEGORIES), value=CATEGORIES[0], style=Pack(width=200))
        self.note_input = toga.TextInput(placeholder="Заметка", style=Pack(width=200))
        self.error_label = toga.Label("", style=Pack(color=ERROR_COLOR, width=220, margin_top=6))
        add_button = toga.Button("Добавить", on_press=self.add_expense,
                                 style=Pack(width=200, margin_top=8))

        form = toga.Box(style=Pack(direction=COLUMN, margin=12, width=240))
        for label_text, widget in (("Дата", self.date_input), ("Сумма", self.amount_input),
                                   ("Категория", self.category_input), ("Заметка", self.note_input)):
            form.add(toga.Label(label_text, style=Pack(margin_top=6)))
            form.add(widget)
        form.add(add_button)
        form.add(self.error_label)

        self.total_label = toga.Label("", style=Pack(font_size=18, font_weight=BOLD, margin_bottom=8))
        self.table = toga.Table(columns=["Дата", "Сумма", "Категория", "Заметка"],
                                style=Pack(flex=1))
        delete_button = toga.Button("Удалить выбранное", on_press=self.delete_selected,
                                    style=Pack(margin_top=8))
        self.bars = toga.Box(style=Pack(direction=COLUMN, margin_top=6))

        side = toga.Box(style=Pack(direction=COLUMN, margin=12, flex=1))
        side.add(self.total_label)
        side.add(self.table)
        side.add(delete_button)
        side.add(toga.Label("По категориям", style=Pack(font_weight=BOLD, margin_top=12)))
        side.add(self.bars)

        root = toga.Box(style=Pack(direction=ROW))
        root.add(form)
        root.add(side)

        self.main_window = toga.MainWindow(title="Трекер расходов", size=(900, 620))
        self.main_window.content = root
        self.refresh()
        self.main_window.show()

    def refresh(self):
        """Перерисовывает итог, таблицу и полосы по категориям."""
        self.total_label.text = f"Итого: {self.ledger.total()}"
        self.table.data = [(e.day.isoformat(), str(e.amount), e.category, e.note)
                           for e in self.ledger.items]

        totals = self.ledger.total_by_category()
        biggest = max(totals.values(), default=0)
        self.bars.clear()
        for name in CATEGORIES:
            value = totals.get(name, 0)
            ratio = float(value / biggest) if biggest else 0.0
            row = toga.Box(style=Pack(direction=ROW, margin_bottom=4))
            row.add(toga.Label(name, style=Pack(width=110)))
            row.add(toga.ProgressBar(max=1.0, value=ratio, style=Pack(flex=1, margin_top=8)))
            row.add(toga.Label(str(value), style=Pack(width=90)))
            self.bars.add(row)

    def add_expense(self, widget=None):
        """Добавляет расход из формы. Возвращает текст ошибки или None."""
        try:
            day = parse_date(self.date_input.value)
            amount = parse_amount(self.amount_input.value)
            self.ledger.add(day, amount, self.category_input.value, self.note_input.value)
        except ExpenseError as err:
            self.error_label.text = str(err)
            return str(err)
        self.error_label.text = ""
        self.amount_input.value = ""
        self.note_input.value = ""
        self.refresh()
        self.save()
        return None

    def delete_selected(self, widget=None):
        """Удаляет строку, выбранную в таблице."""
        row = self.table.selection
        if row is None:
            self.error_label.text = "Сначала выберите строку в таблице"
            return False
        return self.delete_row(row)

    def delete_row(self, row) -> bool:
        index = self.table.data.index(row)
        self.ledger.remove(index)
        self.error_label.text = ""
        self.refresh()
        self.save()
        return True

    def save(self):
        # Сохраняем после каждого изменения: в Toga нет удобного хука перед выходом
        self.ledger.save(self.data_file)


def main():
    ledger = Ledger.open(DATA_FILE)
    return TrackerApp("Трекер расходов", "org.example.expenses", ledger=ledger, data_file=DATA_FILE)


if __name__ == "__main__":
    main().main_loop()
