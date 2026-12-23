"""Трекер расходов: интерфейс на customtkinter. Логика — в shared/expenses.py."""
import sys
from datetime import date
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"
THEMES = {"Светлая": "light", "Тёмная": "dark", "Системная": "system"}


class TrackerApp(ctk.CTk):
    def __init__(self, ledger: Ledger | None = None, data_file: Path = DATA_FILE):
        super().__init__()
        self.title("Трекер расходов")
        self.geometry("720x600")
        self.ledger = ledger if ledger is not None else Ledger()
        self.data_file = data_file
        self.row_widgets: list[ctk.CTkFrame] = []
        self.delete_buttons: list[ctk.CTkButton] = []

        # Верхняя строка: заголовок и переключатель темы
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 0))
        ctk.CTkLabel(top, text="Трекер расходов", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")
        self.theme_switch = ctk.CTkSegmentedButton(top, values=list(THEMES), command=self.change_theme)
        self.theme_switch.set("Системная")
        self.theme_switch.pack(side="right")

        # Форма добавления: поля в сетке
        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=12, pady=10)
        self.date_entry = ctk.CTkEntry(form, width=130)
        self.date_entry.insert(0, date.today().isoformat())
        self.amount_entry = ctk.CTkEntry(form, width=130, placeholder_text="Сумма")
        self.category_box = ctk.CTkOptionMenu(form, values=list(CATEGORIES), width=150)
        self.note_entry = ctk.CTkEntry(form, width=260, placeholder_text="Заметка")
        self.add_button = ctk.CTkButton(form, text="Добавить", width=110, command=self.add_expense)

        self.date_entry.grid(row=0, column=0, padx=8, pady=8)
        self.amount_entry.grid(row=0, column=1, padx=8, pady=8)
        self.category_box.grid(row=0, column=2, padx=8, pady=8)
        self.note_entry.grid(row=1, column=0, columnspan=2, padx=8, pady=(0, 8), sticky="w")
        self.add_button.grid(row=1, column=2, padx=8, pady=(0, 8))
        self.note_entry.bind("<Return>", lambda event: self.add_expense())

        # Список расходов: прокручиваемая область, строка на каждую запись
        self.list_frame = ctk.CTkScrollableFrame(self, label_text="Расходы")
        self.list_frame.pack(fill="both", expand=True, padx=12)

        # Нижняя часть: итоги по категориям и общая сумма
        bottom = ctk.CTkFrame(self)
        bottom.pack(fill="x", padx=12, pady=12)
        self.totals_label = ctk.CTkLabel(bottom, text="", justify="left", anchor="w")
        self.totals_label.pack(side="left", padx=10, pady=8)
        self.total_label = ctk.CTkLabel(bottom, text="", font=ctk.CTkFont(size=15, weight="bold"))
        self.total_label.pack(side="right", padx=10)

        # Закрытие окна: сначала сохраняем данные, потом закрываем
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.refresh()

    def change_theme(self, choice: str):
        ctk.set_appearance_mode(THEMES[choice])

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
        self.refresh()

    def delete_expense(self, index: int):
        self.ledger.remove(index)
        self.refresh()

    def refresh(self):
        # Старые строки удаляем и создаём заново: проще, чем менять их на месте
        for row in self.row_widgets:
            row.destroy()
        self.row_widgets = []
        self.delete_buttons = []

        for index, e in enumerate(self.ledger.items):
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=e.day.isoformat(), width=100, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=str(e.amount), width=90, anchor="e").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=e.category, width=120, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=e.note, anchor="w").pack(side="left", padx=4, fill="x", expand=True)
            # index=index фиксирует номер строки в момент создания кнопки (см. раздел 5.5)
            button = ctk.CTkButton(row, text="×", width=30,
                                   command=lambda index=index: self.delete_expense(index))
            button.pack(side="right", padx=4)
            self.row_widgets.append(row)
            self.delete_buttons.append(button)

        totals = self.ledger.total_by_category()
        self.totals_label.configure(
            text="\n".join(f"{category}: {total}" for category, total in totals.items()) or "Пока нет расходов")
        self.total_label.configure(text=f"Итого: {self.ledger.total()}")

    def on_close(self):
        self.ledger.save(self.data_file)
        self.destroy()


def load_ledger(path: Path) -> Ledger:
    return Ledger.open(path)


def main():
    ctk.set_default_color_theme("blue")
    app = TrackerApp(load_ledger(DATA_FILE), DATA_FILE)
    app.mainloop()


if __name__ == "__main__":
    main()
