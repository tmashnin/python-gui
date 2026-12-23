"""Трекер расходов: интерфейс на Tkinter (стандартная библиотека). Логика — в shared/expenses.py."""
import sys
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import messagebox, ttk

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"


class TrackerApp(tk.Tk):
    def __init__(self, ledger: Ledger | None = None, data_file: Path = DATA_FILE):
        super().__init__()
        self.title("Трекер расходов")
        self.geometry("680x600")
        self.ledger = ledger if ledger is not None else Ledger()
        self.data_file = data_file

        # Форма добавления: подписи и поля в сетке
        form = ttk.Frame(self, padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Дата:").grid(row=0, column=0, sticky="w", pady=2)
        self.date_entry = ttk.Entry(form, width=14)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=0, column=1, sticky="w", padx=4)

        ttk.Label(form, text="Сумма:").grid(row=1, column=0, sticky="w", pady=2)
        self.amount_entry = ttk.Entry(form, width=14)
        self.amount_entry.grid(row=1, column=1, sticky="w", padx=4)

        ttk.Label(form, text="Категория:").grid(row=2, column=0, sticky="w", pady=2)
        self.category_box = ttk.Combobox(form, values=CATEGORIES, state="readonly", width=14)
        self.category_box.set(CATEGORIES[0])
        self.category_box.grid(row=2, column=1, sticky="w", padx=4)

        ttk.Label(form, text="Заметка:").grid(row=3, column=0, sticky="w", pady=2)
        self.note_entry = ttk.Entry(form, width=30)
        self.note_entry.grid(row=3, column=1, sticky="w", padx=4)

        self.add_button = ttk.Button(form, text="Добавить", command=self.add_expense)
        self.add_button.grid(row=4, column=1, sticky="w", padx=4, pady=6)
        # Enter в поле заметки тоже добавляет расход
        self.note_entry.bind("<Return>", lambda event: self.add_expense())

        # Таблица расходов
        table_frame = ttk.Frame(self, padding=(10, 0))
        table_frame.pack(fill="both", expand=True)
        self.table = ttk.Treeview(
            table_frame, columns=("day", "amount", "category", "note"),
            show="headings", selectmode="browse", height=8,
        )
        for col, title, width in (
            ("day", "Дата", 100), ("amount", "Сумма", 90),
            ("category", "Категория", 120), ("note", "Заметка", 220),
        ):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="e" if col == "amount" else "w")
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        scrollbar.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)

        # Итоги по категориям
        totals_frame = ttk.Frame(self, padding=10)
        totals_frame.pack(fill="x")
        ttk.Label(totals_frame, text="По категориям:").pack(anchor="w")
        self.totals = ttk.Treeview(totals_frame, columns=("category", "sum"), show="headings", height=6)
        self.totals.heading("category", text="Категория")
        self.totals.heading("sum", text="Сумма")
        self.totals.column("category", width=200)
        self.totals.column("sum", width=120, anchor="e")
        self.totals.pack(fill="x", pady=4)

        # Нижняя строка: общий итог и удаление
        bottom = ttk.Frame(self, padding=10)
        bottom.pack(fill="x")
        self.total_label = ttk.Label(bottom, text="")
        self.total_label.pack(side="left")
        ttk.Button(bottom, text="Удалить выбранное", command=self.delete_selected).pack(side="right")

        # Закрытие окна: сначала сохраняем данные, потом закрываем
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.refresh()

    def add_expense(self):
        try:
            day = parse_date(self.date_entry.get())
            amount = parse_amount(self.amount_entry.get())
            self.ledger.add(day, amount, self.category_box.get(), self.note_entry.get())
        except ExpenseError as err:
            messagebox.showerror("Проверьте ввод", str(err), parent=self)
            return
        self.amount_entry.delete(0, "end")
        self.note_entry.delete(0, "end")
        self.amount_entry.focus_set()
        self.refresh()

    def delete_selected(self):
        selected = self.table.selection()
        if not selected:
            return
        # Идентификатор строки Treeview совпадает с индексом записи в журнале
        self.ledger.remove(int(selected[0]))
        self.refresh()

    def refresh(self):
        self.table.delete(*self.table.get_children())
        for index, e in enumerate(self.ledger.items):
            self.table.insert(
                "", "end", iid=str(index),
                values=(e.day.isoformat(), str(e.amount), e.category, e.note),
            )

        self.totals.delete(*self.totals.get_children())
        for category, total in self.ledger.total_by_category().items():
            self.totals.insert("", "end", values=(category, str(total)))

        self.total_label.config(text=f"Итого: {self.ledger.total()}")

    def on_close(self):
        self.ledger.save(self.data_file)
        self.destroy()


def load_ledger(path: Path) -> Ledger:
    return Ledger.open(path)


def main():
    app = TrackerApp(load_ledger(DATA_FILE), DATA_FILE)
    app.mainloop()


if __name__ == "__main__":
    main()
