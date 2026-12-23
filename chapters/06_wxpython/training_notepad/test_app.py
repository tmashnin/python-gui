"""Проверка блокнота: логика без окна, затем окно. Вторая часть требует экран."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from notes import Document  # noqa: E402


class DocumentLogicTests(unittest.TestCase):
    def test_new_document_is_not_dirty(self):
        self.assertFalse(Document().dirty)

    def test_changed_text_is_dirty_and_title_shows_star(self):
        doc = Document("a")
        doc.text = "ab"
        self.assertTrue(doc.dirty)
        self.assertIn("*", doc.title())

    def test_save_and_open_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "note.txt"
            doc = Document("Привет")
            doc.save(path)
            self.assertFalse(doc.dirty)
            reopened = Document.open(path)
            self.assertEqual(reopened.text, "Привет")
            self.assertEqual(reopened.title(), "note.txt — Блокнот")

    def test_save_without_path_raises(self):
        with self.assertRaises(ValueError):
            Document("x").save()


import wx  # noqa: E402
from app import NotepadFrame  # noqa: E402


class NotepadWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wx_app = wx.App(False)

    def setUp(self):
        self.frame = NotepadFrame()

    def tearDown(self):
        self.frame.Destroy()

    def test_typing_marks_document_dirty(self):
        self.frame.editor.SetValue("текст")
        self.assertTrue(self.frame.doc.dirty)
        self.assertIn("*", self.frame.GetTitle())

    def test_save_as_clears_dirty_flag(self):
        self.frame.editor.SetValue("текст")
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "a.txt"
            self.frame.doc.save(target)
            self.frame.update_title()
            self.assertFalse(self.frame.doc.dirty)
            self.assertEqual(self.frame.GetTitle(), "a.txt — Блокнот")

    def test_close_with_changes_asks_and_can_cancel(self):
        self.frame.editor.SetValue("не сохранено")
        dialog = mock.MagicMock()
        dialog.ShowModal.return_value = wx.ID_CANCEL
        event = mock.MagicMock()
        with mock.patch.object(wx, "MessageDialog", return_value=dialog):
            self.frame.on_close(event)
        event.Veto.assert_called_once()
        event.Skip.assert_not_called()

    def test_close_without_changes_skips_dialog(self):
        event = mock.MagicMock()
        with mock.patch.object(wx, "MessageDialog") as dialog:
            self.frame.on_close(event)
        dialog.assert_not_called()
        event.Skip.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
