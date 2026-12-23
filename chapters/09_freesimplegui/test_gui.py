"""Проверки трекера на FreeSimpleGUI. Окно создаётся, но цикл событий не запускается."""
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import app
from expenses import Ledger


def form_values(date_text="2026-12-10", amount="", category="Продукты", note="", table=None):
    """Словарь значений, как его возвращает window.read()."""
    return {"-DATE-": date_text, "-AMOUNT-": amount, "-CATEGORY-": category,
            "-NOTE-": note, "-TABLE-": table or []}


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "expenses.json"
        self.ledger = Ledger()
        self.window = app.make_window()
        app.refresh(self.window, self.ledger)

    def tearDown(self):
        self.window.close()
        self.tmp.cleanup()

    def table_rows(self):
        # get() вернёт номера выбранных строк, а содержимое таблицы — в атрибуте Values
        return self.window["-TABLE-"].Values

    def test_empty_ledger(self):
        self.assertEqual(self.window["-TOTAL-"].get(), "Итого: 0.00")
        self.assertEqual(self.table_rows(), [])

    def test_add_expense_updates_window_and_file(self):
        error = app.add_expense(self.window,
                                form_values(amount="1 250,50", note="Обед"),
                                self.ledger, self.path)
        self.assertIsNone(error)
        self.assertEqual(len(self.ledger.items), 1)
        self.assertEqual(self.window["-TOTAL-"].get(), "Итого: 1250.50")
        self.assertEqual(len(self.table_rows()), 1)
        self.assertEqual(self.table_rows()[0][2], "Продукты")
        self.assertTrue(self.path.exists())
        self.assertEqual(self.window["-ERROR-"].get(), "")

    def test_bad_amount_shows_error(self):
        error = app.add_expense(self.window, form_values(amount="abc"), self.ledger, self.path)
        self.assertIn("Не число", error)
        self.assertEqual(self.ledger.items, [])
        self.assertIn("Не число", self.window["-ERROR-"].get())

    def test_bad_date_shows_error(self):
        error = app.add_expense(self.window, form_values("10.12.2026", "10"), self.ledger, self.path)
        self.assertIn("ГГГГ-ММ-ДД", error)
        self.assertEqual(self.ledger.items, [])

    def test_delete_selected_row(self):
        self.ledger.add(date(2026, 12, 1), Decimal("100"), "Продукты")
        self.ledger.add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        app.refresh(self.window, self.ledger)

        self.assertTrue(app.delete_selected(self.window, form_values(table=[1]),
                                            self.ledger, self.path))
        self.assertEqual([e.category for e in self.ledger.items], ["Продукты"])
        self.assertEqual(self.window["-TOTAL-"].get(), "Итого: 100.00")
        self.assertEqual(len(self.table_rows()), 1)

    def test_delete_without_selection_does_nothing(self):
        self.ledger.add(date(2026, 12, 1), Decimal("100"), "Продукты")
        app.refresh(self.window, self.ledger)

        self.assertFalse(app.delete_selected(self.window, form_values(table=[]),
                                             self.ledger, self.path))
        self.assertEqual(len(self.ledger.items), 1)
        self.assertIn("Сначала выберите", self.window["-ERROR-"].get())

    def test_saved_file_loads_back(self):
        app.add_expense(self.window, form_values(amount="7,5", note="проверка"),
                        self.ledger, self.path)
        loaded = Ledger.load(self.path)
        self.assertEqual(loaded.total(), Decimal("7.5"))
        self.assertEqual(loaded.items[0].note, "проверка")


if __name__ == "__main__":
    unittest.main()
