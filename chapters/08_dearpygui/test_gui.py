"""Проверки трекера на Dear PyGui. Окно не открывается: проверяем элементы и callback-функции."""
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import dearpygui.dearpygui as dpg

import app
from expenses import Ledger

SLOT_ROWS = 1  # в таблице Dear PyGui дети со слотом 1 — строки, слот 0 — колонки


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = {"ledger": Ledger(), "file": Path(self.tmp.name) / "expenses.json"}
        dpg.create_context()
        app.build_ui(self.state)

    def tearDown(self):
        dpg.destroy_context()
        self.tmp.cleanup()

    def fill_form(self, amount, note="", day="2026-12-10", category="Продукты"):
        dpg.set_value(self.state["date"], day)
        dpg.set_value(self.state["amount"], amount)
        dpg.set_value(self.state["category"], category)
        dpg.set_value(self.state["note"], note)

    def row_count(self):
        return len(dpg.get_item_children(self.state["table"], SLOT_ROWS))

    def test_empty_ledger_shows_zero_total(self):
        self.assertEqual(dpg.get_value(self.state["total"]), "Итого: 0.00")
        self.assertEqual(self.row_count(), 0)

    def test_add_expense_updates_total_table_and_file(self):
        self.fill_form("1 250,50", note="Обед")
        app.add_expense(None, None, self.state)

        self.assertEqual(len(self.state["ledger"].items), 1)
        self.assertEqual(dpg.get_value(self.state["total"]), "Итого: 1250.50")
        self.assertEqual(self.row_count(), 1)
        self.assertEqual(dpg.get_value(self.state["amount"]), "")  # поле очищено
        self.assertTrue(self.state["file"].exists())

    def test_bad_amount_shows_error_and_adds_nothing(self):
        self.fill_form("abc")
        app.add_expense(None, None, self.state)

        self.assertEqual(self.state["ledger"].items, [])
        self.assertIn("Не число", dpg.get_value(self.state["error"]))

    def test_bad_date_shows_error(self):
        self.fill_form("10", day="10.12.2026")
        app.add_expense(None, None, self.state)

        self.assertEqual(self.state["ledger"].items, [])
        self.assertIn("ГГГГ-ММ-ДД", dpg.get_value(self.state["error"]))

    def test_delete_removes_row(self):
        self.state["ledger"].add(date(2026, 12, 1), Decimal("100"), "Продукты")
        self.state["ledger"].add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        app.refresh(self.state)
        app.delete_expense(None, None, (self.state, 0))

        self.assertEqual(len(self.state["ledger"].items), 1)
        self.assertEqual(dpg.get_value(self.state["total"]), "Итого: 50.00")
        self.assertEqual(self.row_count(), 1)

    def test_bars_follow_category_totals(self):
        self.state["ledger"].add(date(2026, 12, 1), Decimal("30"), "Транспорт")
        app.refresh(self.state)
        ys = dpg.get_value(self.state["bars"])[1]
        self.assertEqual(ys[app.CATEGORIES.index("Транспорт")], 30.0)
        self.assertEqual(sum(ys), 30.0)


if __name__ == "__main__":
    unittest.main()
