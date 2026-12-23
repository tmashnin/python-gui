"""Трекер расходов на pywebview: интерфейс на HTML/JS, логика и данные — в Python.

Логика — в shared/expenses.py.
"""
import os
os.environ.setdefault("QT_API", "pyqt6")  # выбрать PyQt6 до импорта webview

import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import webview

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"
UI_FILE = Path(__file__).with_name("ui.html")


def money(value) -> str:
    """Сумма с двумя знаками: 180 -> '180.00'. Одинаково в итоге, таблице и полосах."""
    return f"{Decimal(value):.2f}"


class Api:
    """Методы, которые JavaScript вызывает как window.pywebview.api.<имя>.

    Каждый метод возвращает состояние целиком (словарь), и страница перерисовывается.
    Возвращаемые значения должны быть простыми: строки, числа, списки и словари.
    """

    def __init__(self, ledger: Ledger, path: Path):
        self.ledger = ledger
        self.path = path

    def state(self, error: str = "") -> dict:
        totals = self.ledger.total_by_category()
        biggest = max(totals.values(), default=Decimal("0"))
        return {
            "today": date.today().isoformat(),
            "categories": list(CATEGORIES),
            "total": money(self.ledger.total()),
            "rows": [[e.day.isoformat(), money(e.amount), e.category, e.note]
                     for e in self.ledger.items],
            "bars": [[name, money(totals.get(name, 0)),
                      float(totals.get(name, 0) / biggest) if biggest else 0.0]
                     for name in CATEGORIES],
            "error": error,
        }

    def add(self, day_text: str, amount_text: str, category: str, note: str) -> dict:
        try:
            day = parse_date(day_text)
            amount = parse_amount(amount_text)
            self.ledger.add(day, amount, category, note)
        except ExpenseError as err:
            return self.state(str(err))
        self.save()
        return self.state()

    def delete(self, index: int) -> dict:
        self.ledger.remove(index)
        self.save()
        return self.state()

    def save(self):
        # Сохраняем после каждого изменения: окно может закрыться в любой момент
        self.ledger.save(self.path)


def main():
    ledger = Ledger.open(DATA_FILE)
    api = Api(ledger, DATA_FILE)
    html = UI_FILE.read_text(encoding="utf-8")
    webview.create_window("Трекер расходов", html=html, js_api=api, width=960, height=640)
    webview.start(gui="qt")


if __name__ == "__main__":
    main()
