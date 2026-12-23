"""Трекер расходов на FreeSimpleGUI. Логика — в shared/expenses.py."""
import sys
from datetime import date
from pathlib import Path

import FreeSimpleGUI as sg

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"
HEADINGS = ["Дата", "Сумма", "Категория", "Заметка"]


def make_window():
    form = [
        [sg.Text("Дата", size=(10, 1)), sg.Input(date.today().isoformat(), key="-DATE-", size=(16, 1))],
        [sg.Text("Сумма", size=(10, 1)), sg.Input("", key="-AMOUNT-", size=(16, 1))],
        [sg.Text("Категория", size=(10, 1)),
         sg.Combo(CATEGORIES, default_value=CATEGORIES[0], key="-CATEGORY-", readonly=True, size=(14, 1))],
        [sg.Text("Заметка", size=(10, 1)), sg.Input("", key="-NOTE-", size=(16, 1))],
        [sg.Button("Добавить", key="-ADD-", bind_return_key=True, size=(14, 1))],
        [sg.Text("", key="-ERROR-", text_color="red", size=(34, 2))],
    ]
    right = [
        [sg.Text("", key="-TOTAL-", font=("Arial", 14, "bold"))],
        [sg.Table(values=[], headings=HEADINGS, key="-TABLE-", num_rows=12,
                  col_widths=[12, 10, 14, 18], auto_size_columns=False,
                  justification="left", select_mode=sg.TABLE_SELECT_MODE_BROWSE)],
        [sg.Button("Удалить выбранное", key="-DELETE-")],
    ]
    layout = [[sg.Column(form), sg.VSeparator(), sg.Column(right)]]
    return sg.Window("Трекер расходов", layout, finalize=True)


def refresh(window, ledger: Ledger):
    """Показывает итог и заполняет таблицу строками из ledger."""
    rows = [[e.day.isoformat(), str(e.amount), e.category, e.note] for e in ledger.items]
    window["-TABLE-"].update(values=rows)
    window["-TOTAL-"].update(f"Итого: {ledger.total()}")


def add_expense(window, values, ledger: Ledger, path: Path):
    """Добавляет расход из формы. Возвращает текст ошибки или None, если всё хорошо."""
    try:
        day = parse_date(values["-DATE-"])
        amount = parse_amount(values["-AMOUNT-"])
        ledger.add(day, amount, values["-CATEGORY-"], values["-NOTE-"])
    except ExpenseError as err:
        window["-ERROR-"].update(str(err))
        return str(err)
    window["-ERROR-"].update("")
    window["-AMOUNT-"].update("")
    window["-NOTE-"].update("")
    refresh(window, ledger)
    ledger.save(path)
    return None


def delete_selected(window, values, ledger: Ledger, path: Path) -> bool:
    """Удаляет строку, выбранную в таблице. Возвращает False, если ничего не выбрано."""
    selected = values["-TABLE-"]   # список номеров выбранных строк
    if not selected:
        window["-ERROR-"].update("Сначала выберите строку в таблице")
        return False
    ledger.remove(selected[0])
    window["-ERROR-"].update("")
    refresh(window, ledger)
    ledger.save(path)
    return True


def load_ledger(path: Path) -> Ledger:
    return Ledger.open(path)


def main():
    ledger = load_ledger(DATA_FILE)
    window = make_window()
    refresh(window, ledger)
    while True:
        event, values = window.read()
        if event == sg.WIN_CLOSED:
            break
        if event == "-ADD-":
            add_expense(window, values, ledger, DATA_FILE)
        elif event == "-DELETE-":
            delete_selected(window, values, ledger, DATA_FILE)
    window.close()


if __name__ == "__main__":
    main()
