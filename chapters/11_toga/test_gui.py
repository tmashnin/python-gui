"""Проверки трекера на Toga. Приложение создаётся и строит окно, цикл событий не запускается."""
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import app
from expenses import CATEGORIES, Ledger


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "expenses.json"
        self.tracker = app.TrackerApp("Test", "org.example.tracker-test",
                                      ledger=Ledger(), data_file=self.path)
        self.tracker.startup()   # строит окно, но не запускает главный цикл

    def tearDown(self):
        self.tmp.cleanup()

    def fill(self, amount, note="", day="2026-12-10", category="Продукты"):
        self.tracker.date_input.value = day
        self.tracker.amount_input.value = amount
        self.tracker.category_input.value = category
        self.tracker.note_input.value = note

    def test_empty_ledger(self):
        t = self.tracker
        self.assertEqual(t.total_label.text, "Итого: 0.00")
        self.assertEqual(len(t.table.data), 0)
        self.assertEqual(len(t.bars.children), len(CATEGORIES))

    def test_add_expense_updates_view_and_file(self):
        self.fill("1 250,50", note="Обед")
        error = self.tracker.add_expense()

        t = self.tracker
        self.assertIsNone(error)
        self.assertEqual(len(t.ledger.items), 1)
        self.assertEqual(t.total_label.text, "Итого: 1250.50")
        self.assertEqual(len(t.table.data), 1)
        self.assertEqual(t.amount_input.value, "")
        self.assertEqual(t.error_label.text, "")
        self.assertTrue(self.path.exists())

    def test_bad_amount_shows_error(self):
        self.fill("abc")
        error = self.tracker.add_expense()

        self.assertIn("Не число", error)
        self.assertEqual(self.tracker.ledger.items, [])
        self.assertIn("Не число", self.tracker.error_label.text)

    def test_bad_date_shows_error(self):
        self.fill("10", day="10.12.2026")
        self.tracker.add_expense()

        self.assertEqual(self.tracker.ledger.items, [])
        self.assertIn("ГГГГ-ММ-ДД", self.tracker.error_label.text)

    def test_delete_row_removes_it(self):
        t = self.tracker
        t.ledger.add(date(2026, 12, 1), Decimal("100"), "Продукты")
        t.ledger.add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        t.refresh()

        # Строка из таблицы: в реальном окне её возвращает table.selection
        self.assertTrue(t.delete_row(t.table.data[1]))

        self.assertEqual([e.category for e in t.ledger.items], ["Продукты"])
        self.assertEqual(t.total_label.text, "Итого: 100.00")
        self.assertEqual(len(t.table.data), 1)

    def test_bars_scale_to_biggest_category(self):
        t = self.tracker
        t.ledger.add(date(2026, 12, 1), Decimal("200"), "Продукты")
        t.ledger.add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        t.refresh()

        bars = {name: t.bars.children[i].children[1].value
                for i, name in enumerate(CATEGORIES)}
        self.assertEqual(bars["Продукты"], 1.0)
        self.assertEqual(bars["Транспорт"], 0.25)
        self.assertEqual(bars["Дом"], 0.0)


if __name__ == "__main__":
    unittest.main()
