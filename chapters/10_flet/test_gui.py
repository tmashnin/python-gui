"""Проверки трекера на Flet. Окно не открывается: страница заменена заглушкой."""
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import app
from expenses import CATEGORIES, Ledger


class FakePage:
    """Заглушка страницы: собирает элементы и считает обновления, окна нет."""

    def __init__(self):
        self.controls = []
        self.updates = 0
        self.title = ""

    def add(self, *controls):
        self.controls.extend(controls)

    def update(self):
        self.updates += 1


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "expenses.json"
        self.ledger = Ledger()
        self.c = app.build(FakePage(), self.ledger, self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def fill(self, amount, note="", day="2026-12-10", category="Продукты"):
        self.c["date"].value = day
        self.c["amount"].value = amount
        self.c["category"].value = category
        self.c["note"].value = note

    def rows(self):
        return self.c["table"].rows

    def test_empty_ledger(self):
        self.assertEqual(self.c["total"].value, "Итого: 0.00")
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.c["page"].updates, 1)  # build() вызывает refresh один раз

    def test_add_expense_updates_view_and_file(self):
        self.fill("1 250,50", note="Обед")
        error = app.add_expense(self.c)

        self.assertIsNone(error)
        self.assertEqual(len(self.ledger.items), 1)
        self.assertEqual(self.c["total"].value, "Итого: 1250.50")
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.c["amount"].value, "")
        self.assertEqual(self.c["error"].value, "")
        self.assertTrue(self.path.exists())

    def test_enter_in_amount_adds_expense(self):
        self.fill("100")
        self.c["amount"].on_submit(None)   # то же, что Enter в поле суммы
        self.assertEqual(len(self.ledger.items), 1)

    def test_bad_amount_shows_error(self):
        self.fill("abc")
        error = app.add_expense(self.c)

        self.assertIn("Не число", error)
        self.assertEqual(self.ledger.items, [])
        self.assertIn("Не число", self.c["error"].value)

    def test_bad_date_shows_error(self):
        self.fill("10", day="10.12.2026")
        app.add_expense(self.c)

        self.assertEqual(self.ledger.items, [])
        self.assertIn("ГГГГ-ММ-ДД", self.c["error"].value)

    def test_delete_button_removes_row(self):
        self.ledger.add(date(2026, 12, 1), Decimal("100"), "Продукты")
        self.ledger.add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        app.refresh(self.c)

        # Кнопка удаления второй строки: номер 1 зафиксирован в лямбде
        delete_button = self.rows()[1].cells[4].content
        delete_button.on_click(None)

        self.assertEqual([e.category for e in self.ledger.items], ["Продукты"])
        self.assertEqual(self.c["total"].value, "Итого: 100.00")
        self.assertEqual(len(self.rows()), 1)

    def test_bars_scale_to_biggest_category(self):
        self.ledger.add(date(2026, 12, 1), Decimal("200"), "Продукты")
        self.ledger.add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        app.refresh(self.c)

        bars = {CATEGORIES[i]: self.c["bars"].controls[i].controls[1].value
                for i in range(len(CATEGORIES))}
        self.assertEqual(bars["Продукты"], 1.0)
        self.assertEqual(bars["Транспорт"], 0.25)
        self.assertEqual(bars["Дом"], 0.0)


if __name__ == "__main__":
    unittest.main()
