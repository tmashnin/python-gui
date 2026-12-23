"""Проверка интерфейса трекера без экрана (QT_QPA_PLATFORM=offscreen)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

import app as tracker  # noqa: E402

qt_app = QApplication.instance() or QApplication([])


class TrackerWindowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "expenses.json"
        self.win = tracker.MainWindow(data_file=self.data)

    def tearDown(self):
        self.win.close()
        self.tmp.cleanup()

    def enter(self, amount, note=""):
        self.win.amount_edit.setText(amount)
        self.win.note_edit.setText(note)
        self.win.add_button.click()

    def test_add_expense_updates_table_and_total(self):
        self.enter("1 250,50", "обед")
        self.assertEqual(self.win.table.rowCount(), 1)
        self.assertEqual(self.win.table.item(0, 1).text(), "1250.50")
        self.assertEqual(self.win.table.item(0, 3).text(), "обед")
        self.assertEqual(self.win.total_label.text(), "Итого: 1250.50")

    def test_form_is_cleared_after_add(self):
        self.enter("10")
        self.assertEqual(self.win.amount_edit.text(), "")
        self.assertEqual(self.win.note_edit.text(), "")

    def test_invalid_amount_shows_warning_and_adds_nothing(self):
        with mock.patch.object(QMessageBox, "warning") as warning:
            self.enter("abc")
        warning.assert_called_once()
        self.assertEqual(self.win.table.rowCount(), 0)

    def test_delete_selected(self):
        self.enter("10")
        self.enter("20")
        self.win.table.selectRow(0)
        self.win.delete_button.click()
        self.assertEqual(self.win.table.rowCount(), 1)
        self.assertEqual(self.win.total_label.text(), "Итого: 20.00")

    def test_delete_without_selection_does_nothing(self):
        self.enter("10")
        self.win.table.clearSelection()
        self.win.delete_selected()
        self.assertEqual(self.win.table.rowCount(), 1)

    def test_close_saves_file(self):
        self.enter("42", "тест")
        self.win.close()
        self.assertTrue(self.data.exists())
        loaded = tracker.load_ledger(self.data)
        self.assertEqual(len(loaded.items), 1)
        self.assertEqual(str(loaded.total()), "42.00")
        self.assertEqual(loaded.items[0].note, "тест")


if __name__ == "__main__":
    unittest.main(verbosity=2)
