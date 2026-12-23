"""Трекер расходов на Dear PyGui. Логика — в shared/expenses.py."""
import sys
from datetime import date
from pathlib import Path

import dearpygui.dearpygui as dpg

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"
ERROR_COLOR = (230, 70, 70)

# Шрифты с кириллицей: встроенный шрифт Dear PyGui её не содержит
FONT_CANDIDATES = (
    "C:/Windows/Fonts/arial.ttf",                          # Windows
    "/System/Library/Fonts/Supplemental/Arial.ttf",        # macOS
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",     # Linux (Debian, Ubuntu)
)


def load_font(size: int = 18):
    """Подключает первый найденный шрифт с кириллицей. Возвращает None, если ни один не найден."""
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            with dpg.font_registry():
                font = dpg.add_font(path, size)
            return font
    return None


def build_ui(state: dict):
    """Создаёт окно. Идентификаторы элементов сохраняются в state, данные — в state['ledger']."""
    with dpg.window(tag="main", label="Трекер расходов", no_close=True):
        with dpg.group(horizontal=True):
            with dpg.child_window(width=300, height=-1, border=True):
                dpg.add_text("Новый расход")
                state["date"] = dpg.add_input_text(label="Дата", width=180,
                                                   default_value=date.today().isoformat())
                state["amount"] = dpg.add_input_text(label="Сумма", width=180, hint="1250,50")
                state["category"] = dpg.add_combo(CATEGORIES, label="Категория", width=180,
                                                  default_value=CATEGORIES[0])
                state["note"] = dpg.add_input_text(label="Заметка", width=180)
                dpg.add_button(label="Добавить", width=180, callback=add_expense, user_data=state)
                state["error"] = dpg.add_text("", color=ERROR_COLOR, wrap=260)

            with dpg.child_window(width=-1, height=-1, border=True):
                state["total"] = dpg.add_text("")
                state["table"] = dpg.add_table(header_row=True, borders_innerH=True,
                                               borders_outerH=True, resizable=True)
                with dpg.plot(label="Итоги по категориям", height=220, width=-1):
                    state["x_axis"] = dpg.add_plot_axis(dpg.mvXAxis, label="Категория")
                    state["y_axis"] = dpg.add_plot_axis(dpg.mvYAxis, label="Сумма")
                    state["bars"] = dpg.add_bar_series([], [], parent=state["y_axis"],
                                                       weight=0.6)

    dpg.set_primary_window("main", True)
    refresh(state)


def refresh(state: dict):
    """Перерисовывает итог, таблицу и график по текущему Ledger."""
    ledger: Ledger = state["ledger"]
    dpg.set_value(state["total"], f"Итого: {ledger.total()}")

    # Таблицу проще пересоздать целиком, чем обновлять строки по одной
    dpg.delete_item(state["table"], children_only=True)
    for title in ("Дата", "Сумма", "Категория", "Заметка", ""):
        dpg.add_table_column(label=title, parent=state["table"])
    for index, e in enumerate(ledger.items):
        with dpg.table_row(parent=state["table"]):
            dpg.add_text(e.day.isoformat())
            dpg.add_text(str(e.amount))
            dpg.add_text(e.category)
            dpg.add_text(e.note)
            dpg.add_button(label="Удалить", callback=delete_expense,
                           user_data=(state, index))

    totals = ledger.total_by_category()
    xs = list(range(len(CATEGORIES)))
    ys = [float(totals.get(c, 0)) for c in CATEGORIES]
    dpg.set_value(state["bars"], [xs, ys])
    dpg.set_axis_ticks(state["x_axis"], tuple((c, i) for i, c in enumerate(CATEGORIES)))
    # Пределы осей задаём явно: запас сверху и по краям, чтобы столбцы не упирались в рамку
    dpg.set_axis_limits(state["x_axis"], -0.5, len(CATEGORIES) - 0.5)
    dpg.set_axis_limits(state["y_axis"], 0, max(ys) * 1.1 or 1)


def add_expense(sender, app_data, user_data):
    state = user_data
    try:
        day = parse_date(dpg.get_value(state["date"]))
        amount = parse_amount(dpg.get_value(state["amount"]))
        state["ledger"].add(day, amount, dpg.get_value(state["category"]),
                            dpg.get_value(state["note"]))
    except ExpenseError as err:
        dpg.set_value(state["error"], str(err))
        return
    dpg.set_value(state["error"], "")
    dpg.set_value(state["amount"], "")
    dpg.set_value(state["note"], "")
    refresh(state)
    save(state)


def delete_expense(sender, app_data, user_data):
    state, index = user_data
    state["ledger"].remove(index)
    refresh(state)
    save(state)


def save(state: dict):
    # Сохраняем сразу после каждого изменения: Dear PyGui не даёт удобного хука на закрытие
    state["ledger"].save(state["file"])


def main():
    state = {
        "ledger": Ledger.open(DATA_FILE),
        "file": DATA_FILE,
    }
    dpg.create_context()
    font = load_font()
    if font is not None:
        dpg.bind_font(font)
    build_ui(state)
    dpg.create_viewport(title="Трекер расходов", width=1100, height=640)
    dpg.setup_dearpygui()
    dpg.show_viewport()
    dpg.start_dearpygui()
    dpg.destroy_context()


if __name__ == "__main__":
    main()
