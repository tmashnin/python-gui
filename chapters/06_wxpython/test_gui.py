"""Проверка интерфейса трекера на wxPython. Нужен экран: на Linux запустите Xvfb и задайте DISPLAY."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wx  # noqa: E402
import app as tracker  # noqa: E402

wx_app = wx.App(False)  # одно приложение на весь процесс


class TrackerFrameTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "expenses.json"
        self.frame = tracker.TrackerFrame(data_file=self.data)

    def tearDown(self):
        self.frame.Destroy()
        self.tmp.cleanup()

    def enter(self, amount, note="", category=None):
        self.frame.amount_ctrl.SetValue(amount)
        self.frame.note_ctrl.SetValue(note)
        if category:
            self.frame.category_ctrl.SetStringSelection(category)
        self.frame.on_add(None)

    def test_add_expense_adds_row_and_total(self):
        self.enter("1 250,50", "обед")
        self.assertEqual(self.frame.list.GetItemCount(), 1)
        self.assertEqual(self.frame.list.GetItemText(0, 1), "1250.50")
        self.assertEqual(self.frame.total_text.GetLabel(), "Итого: 1250.50")

    def test_enter_in_note_field_adds_expense(self):
        self.frame.amount_ctrl.SetValue("15")
        self.frame.note_ctrl.SetValue("кофе")
        event = wx.CommandEvent(wx.wxEVT_TEXT_ENTER, self.frame.note_ctrl.GetId())
        self.frame.note_ctrl.ProcessEvent(event)
        self.assertEqual(self.frame.list.GetItemCount(), 1)

    def test_totals_by_category_text(self):
        self.enter("100", category="Продукты")
        self.enter("50", category="Транспорт")
        self.enter("25", category="Продукты")
        self.assertEqual(self.frame.totals_text.GetLabel(), "Продукты: 125.00\nТранспорт: 50.00")

    def test_form_is_cleared_after_add(self):
        self.enter("10", "кофе")
        self.assertEqual(self.frame.amount_ctrl.GetValue(), "")
        self.assertEqual(self.frame.note_ctrl.GetValue(), "")

    def test_invalid_amount_shows_warning_and_adds_nothing(self):
        with mock.patch.object(wx, "MessageBox") as box:
            self.enter("abc")
        box.assert_called_once()
        self.assertEqual(self.frame.list.GetItemCount(), 0)

    def test_delete_selected_row(self):
        self.enter("10")
        self.enter("20")
        self.frame.list.Select(0)
        self.frame.on_delete(None)
        self.assertEqual(self.frame.list.GetItemCount(), 1)
        self.assertEqual(self.frame.total_text.GetLabel(), "Итого: 20.00")

    def test_delete_without_selection_does_nothing(self):
        self.enter("10")
        self.frame.on_delete(None)
        self.assertEqual(self.frame.list.GetItemCount(), 1)

    def test_status_bar_counts_records(self):
        self.enter("10")
        self.enter("20")
        self.assertEqual(self.frame.GetStatusBar().GetStatusText(), "Записей: 2")

    def test_export_writes_chosen_file(self):
        self.enter("42", "тест")
        target = Path(self.tmp.name) / "copy.json"
        self.frame.export(target)
        loaded = tracker.load_ledger(target)
        self.assertEqual(str(loaded.total()), "42.00")
        self.assertIn("Сохранено", self.frame.GetStatusBar().GetStatusText())

    def test_close_saves_default_file(self):
        self.enter("7", "закрытие")
        self.frame.on_close(wx.CloseEvent())
        self.assertTrue(self.data.exists())
        self.assertEqual(tracker.load_ledger(self.data).items[0].note, "закрытие")


if __name__ == "__main__":
    unittest.main(verbosity=2)
