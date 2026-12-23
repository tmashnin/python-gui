"""Проверка интерфейса трекера. Нужен экран: на Linux без дисплея запустите Xvfb и задайте DISPLAY."""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from tkinter import messagebox
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import app as tracker  # noqa: E402


class TrackerWindowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "expenses.json"
        self.win = tracker.TrackerApp(data_file=self.data)
        self.win.withdraw()  # окно не показываем, но виджеты работают

    def tearDown(self):
        try:
            self.win.destroy()  # тест on_close уже закрыл окно
        except tk.TclError:
            pass
        self.tmp.cleanup()

    def enter(self, amount, note="", category=None):
        self.win.amount_entry.delete(0, "end")
        self.win.amount_entry.insert(0, amount)
        self.win.note_entry.delete(0, "end")
        self.win.note_entry.insert(0, note)
        if category:
            self.win.category_box.set(category)
        self.win.add_button.invoke()

    def test_add_expense_updates_table_and_total(self):
        self.enter("1 250,50", "обед")
        rows = self.win.table.get_children()
        self.assertEqual(len(rows), 1)
        self.assertEqual(self.win.table.item(rows[0])["values"][1], "1250.50")
        self.assertEqual(self.win.total_label.cget("text"), "Итого: 1250.50")

    def test_totals_by_category(self):
        self.enter("100", category="Продукты")
        self.enter("50", category="Транспорт")
        self.enter("25", category="Продукты")
        rows = [self.win.totals.item(r)["values"] for r in self.win.totals.get_children()]
        self.assertEqual(rows, [["Продукты", "125.00"], ["Транспорт", "50.00"]])

    def test_form_is_cleared_after_add(self):
        self.enter("10", "кофе")
        self.assertEqual(self.win.amount_entry.get(), "")
        self.assertEqual(self.win.note_entry.get(), "")

    def test_invalid_amount_shows_error_and_adds_nothing(self):
        with mock.patch.object(messagebox, "showerror") as error:
            self.enter("abc")
        error.assert_called_once()
        self.assertEqual(self.win.table.get_children(), ())

    def test_delete_selected(self):
        self.enter("10")
        self.enter("20")
        self.win.table.selection_set("0")
        self.win.delete_selected()
        self.assertEqual(len(self.win.table.get_children()), 1)
        self.assertEqual(self.win.total_label.cget("text"), "Итого: 20.00")

    def test_delete_without_selection_does_nothing(self):
        self.enter("10")
        self.win.table.selection_remove(self.win.table.selection())
        self.win.delete_selected()
        self.assertEqual(len(self.win.table.get_children()), 1)

    def test_close_saves_file(self):
        self.enter("42", "тест")
        self.win.on_close()
        self.assertTrue(self.data.exists())
        loaded = tracker.load_ledger(self.data)
        self.assertEqual(str(loaded.total()), "42.00")
        self.assertEqual(loaded.items[0].note, "тест")


if __name__ == "__main__":
    unittest.main(verbosity=2)
