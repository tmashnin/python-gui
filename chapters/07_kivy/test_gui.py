"""Проверки трекера на Kivy. Нужен экран (на Linux без монитора: Xvfb, DISPLAY=:99)."""
import os
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

os.environ.setdefault("KIVY_NO_ARGS", "1")  # не разбирать аргументы командной строки

from app import TrackerApp  # noqa: E402
from expenses import Ledger  # noqa: E402


class TrackerAppTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_file = Path(self.tmp.name) / "expenses.json"
        self.app = TrackerApp(Ledger(), self.data_file)
        self.root = self.app.build()  # создаёт экраны без запуска цикла событий

    def tearDown(self):
        self.tmp.cleanup()

    def test_starts_on_list_screen(self):
        self.assertEqual(self.app.sm.current, "list")
        self.assertEqual(self.app.list_screen.total_label.text, "Итого: 0.00")

    def test_add_expense_through_form(self):
        self.app.show("add")
        form = self.app.add_screen
        form.amount_input.text = "1 250,50"
        form.note_input.text = "Обед"
        form.save(None)

        self.assertEqual(len(self.app.ledger.items), 1)
        self.assertEqual(self.app.ledger.total(), Decimal("1250.50"))
        self.assertEqual(self.app.sm.current, "list")
        self.assertIn("Итого: 1250.50", self.app.list_screen.total_label.text)

    def test_bad_amount_keeps_form_open(self):
        self.app.show("add")
        form = self.app.add_screen
        form.amount_input.text = "abc"
        form.save(None)  # ошибка показывается во всплывающем окне

        self.assertEqual(self.app.ledger.items, [])
        self.assertEqual(self.app.sm.current, "add")
        self.assertIn("Не число", form.last_error)

    def test_delete_removes_row_and_updates_total(self):
        self.app.ledger.add(date(2026, 12, 1), Decimal("100"), "Продукты")
        self.app.ledger.add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        self.app.refresh()
        self.app.delete_expense(0)

        self.assertEqual(len(self.app.ledger.items), 1)
        self.assertEqual(self.app.ledger.total(), Decimal("50"))
        self.assertEqual(len(self.app.list_screen.rows.children), 1)

    def test_on_stop_saves_data(self):
        self.app.ledger.add(date(2026, 12, 3), Decimal("7.5"), "Прочее", "проверка")
        self.app.on_stop()

        loaded = Ledger.load(self.data_file)
        self.assertEqual(loaded.total(), Decimal("7.5"))
        self.assertEqual(loaded.items[0].note, "проверка")


if __name__ == "__main__":
    unittest.main()
