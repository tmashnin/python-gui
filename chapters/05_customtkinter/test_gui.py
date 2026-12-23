"""Проверка интерфейса трекера. Нужен экран: на Linux без дисплея запустите Xvfb и задайте DISPLAY."""
import sys
import tempfile
import unittest
from pathlib import Path
from tkinter import messagebox
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import customtkinter as ctk  # noqa: E402
import app as tracker  # noqa: E402


class TrackerWindowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "expenses.json"
        self.win = tracker.TrackerApp(data_file=self.data)
        self.win.withdraw()

    def tearDown(self):
        try:
            self.win.destroy()  # тест on_close уже закрыл окно
        except Exception:
            pass
        ctk.set_appearance_mode("light")
        self.tmp.cleanup()

    def enter(self, amount, note="", category=None):
        self.win.amount_entry.delete(0, "end")
        self.win.amount_entry.insert(0, amount)
        self.win.note_entry.delete(0, "end")
        self.win.note_entry.insert(0, note)
        if category:
            self.win.category_box.set(category)
        self.win.add_button.invoke()

    def test_add_expense_creates_row_and_total(self):
        self.enter("1 250,50", "обед")
        self.assertEqual(len(self.win.row_widgets), 1)
        self.assertEqual(self.win.total_label.cget("text"), "Итого: 1250.50")

    def test_totals_by_category_text(self):
        self.enter("100", category="Продукты")
        self.enter("50", category="Транспорт")
        self.enter("25", category="Продукты")
        self.assertEqual(self.win.totals_label.cget("text"), "Продукты: 125.00\nТранспорт: 50.00")

    def test_form_is_cleared_after_add(self):
        self.enter("10", "кофе")
        self.assertEqual(self.win.amount_entry.get(), "")
        self.assertEqual(self.win.note_entry.get(), "")

    def test_invalid_amount_shows_error_and_adds_nothing(self):
        with mock.patch.object(messagebox, "showerror") as error:
            self.enter("abc")
        error.assert_called_once()
        self.assertEqual(self.win.row_widgets, [])

    def test_delete_button_removes_its_row(self):
        self.enter("10")
        self.enter("20")
        self.win.delete_buttons[0].invoke()
        self.assertEqual(len(self.win.row_widgets), 1)
        self.assertEqual(self.win.total_label.cget("text"), "Итого: 20.00")

    def test_each_delete_button_removes_its_own_row(self):
        # Регрессионная проверка для раздела 5.5: кнопки не должны удалять последнюю строку
        self.enter("1")
        self.enter("2")
        self.enter("3")
        self.win.delete_buttons[1].invoke()
        self.assertEqual([e.amount for e in self.win.ledger.items], [1, 3])

    def test_theme_switch_changes_appearance(self):
        self.win.change_theme("Тёмная")
        self.assertEqual(ctk.get_appearance_mode(), "Dark")
        self.win.change_theme("Светлая")
        self.assertEqual(ctk.get_appearance_mode(), "Light")

    def test_close_saves_file(self):
        self.enter("42", "тест")
        self.win.on_close()
        self.assertTrue(self.data.exists())
        loaded = tracker.load_ledger(self.data)
        self.assertEqual(str(loaded.total()), "42.00")
        self.assertEqual(loaded.items[0].note, "тест")


if __name__ == "__main__":
    unittest.main(verbosity=2)
