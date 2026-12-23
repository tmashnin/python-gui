"""Трекер расходов на Flet. Логика — в shared/expenses.py."""
import sys
from datetime import date
from pathlib import Path

import flet as ft

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"


def build(page, ledger: Ledger, path: Path) -> dict:
    """Создаёт элементы интерфейса. Возвращает словарь: ключ — имя элемента, значение — элемент."""
    c = {"page": page, "ledger": ledger, "file": path}

    c["date"] = ft.TextField(label="Дата", value=date.today().isoformat(), width=220)
    c["amount"] = ft.TextField(label="Сумма", hint_text="1250,50", width=220)
    c["category"] = ft.Dropdown(label="Категория", width=220, value=CATEGORIES[0],
                                options=[ft.dropdown.Option(name) for name in CATEGORIES])
    c["note"] = ft.TextField(label="Заметка", width=220)
    c["error"] = ft.Text("", color=ft.Colors.RED)
    c["add"] = ft.FilledButton("Добавить", on_click=lambda e: add_expense(c))

    # on_submit срабатывает по Enter в поле суммы
    c["amount"].on_submit = lambda e: add_expense(c)

    c["total"] = ft.Text("", size=22, weight=ft.FontWeight.BOLD)
    c["table"] = ft.DataTable(
        columns=[ft.DataColumn(ft.Text(title)) for title in ("Дата", "Сумма", "Категория", "Заметка", "")],
        rows=[],
        column_spacing=18,
    )
    c["bars"] = ft.Column(spacing=6)

    form = ft.Container(
        content=ft.Column([c["date"], c["amount"], c["category"], c["note"], c["add"], c["error"]],
                          spacing=10),
        padding=16,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=12,
    )
    side = ft.Column([c["total"], c["table"], ft.Text("По категориям", weight=ft.FontWeight.BOLD),
                      c["bars"]], spacing=12, expand=True, scroll=ft.ScrollMode.AUTO)
    page.add(ft.Row([form, side], vertical_alignment=ft.CrossAxisAlignment.START, expand=True))
    refresh(c)
    return c


def refresh(c: dict):
    """Перерисовывает итог, таблицу и полосы по категориям."""
    ledger: Ledger = c["ledger"]
    c["total"].value = f"Итого: {ledger.total()}"

    c["table"].rows = []
    for index, e in enumerate(ledger.items):
        c["table"].rows.append(ft.DataRow(cells=[
            ft.DataCell(ft.Text(e.day.isoformat())),
            ft.DataCell(ft.Text(str(e.amount))),
            ft.DataCell(ft.Text(e.category)),
            ft.DataCell(ft.Text(e.note)),
            # Лямбда по умолчанию фиксирует номер строки (см. раздел 10.6)
            ft.DataCell(ft.IconButton(ft.Icons.DELETE, tooltip="Удалить",
                                      on_click=lambda e, index=index: delete_expense(c, index))),
        ]))

    totals = ledger.total_by_category()
    biggest = max(totals.values(), default=0)
    c["bars"].controls = []
    for name in CATEGORIES:
        value = totals.get(name, 0)
        ratio = float(value / biggest) if biggest else 0.0
        c["bars"].controls.append(ft.Row([
            ft.Text(name, width=110),
            ft.ProgressBar(value=ratio, expand=True),
            ft.Text(str(value), width=90, text_align=ft.TextAlign.RIGHT),
        ]))
    c["page"].update()


def add_expense(c: dict):
    """Добавляет расход из формы. Возвращает текст ошибки или None."""
    try:
        day = parse_date(c["date"].value)
        amount = parse_amount(c["amount"].value)
        c["ledger"].add(day, amount, c["category"].value, c["note"].value)
    except ExpenseError as err:
        c["error"].value = str(err)
        c["page"].update()
        return str(err)
    c["error"].value = ""
    c["amount"].value = ""
    c["note"].value = ""
    refresh(c)
    save(c)
    return None


def delete_expense(c: dict, index: int):
    c["ledger"].remove(index)
    refresh(c)
    save(c)


def save(c: dict):
    # Сохраняем после каждого изменения: в web-режиме закрытие страницы не даёт надёжного момента
    c["ledger"].save(c["file"])


def main(page: ft.Page):
    page.title = "Трекер расходов"
    page.window.width = 1000
    page.window.height = 700
    page.padding = 20
    ledger = Ledger.open(DATA_FILE)
    build(page, ledger, DATA_FILE)


if __name__ == "__main__":
    ft.run(main)
