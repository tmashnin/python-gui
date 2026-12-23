"""Проверки логики трекера через Api, без окна. Запускаются везде, где есть Python."""
import os
os.environ.setdefault("QT_API", "pyqt6")  # выбрать PyQt6 до импорта webview

import json
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import app
from expenses import CATEGORIES, Ledger


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "expenses.json"
        self.api = app.Api(Ledger(), self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_empty_state(self):
        s = self.api.state()
        self.assertEqual(s["total"], "0.00")
        self.assertEqual(s["rows"], [])
        self.assertEqual(len(s["bars"]), len(CATEGORIES))
        self.assertEqual(s["categories"], list(CATEGORIES))
        self.assertEqual(s["error"], "")

    def test_add_returns_state_and_saves(self):
        s = self.api.add("2026-12-10", "1 250,50", "Продукты", "Обед")
        self.assertEqual(s["error"], "")
        self.assertEqual(s["total"], "1250.50")
        self.assertEqual(s["rows"], [["2026-12-10", "1250.50", "Продукты", "Обед"]])
        self.assertTrue(self.path.exists())

    def test_bad_amount_returns_error_and_keeps_data(self):
        s = self.api.add("2026-12-10", "abc", "Продукты", "")
        self.assertIn("Не число", s["error"])
        self.assertEqual(s["rows"], [])
        self.assertFalse(self.path.exists())

    def test_bad_date_returns_error(self):
        s = self.api.add("10.12.2026", "10", "Продукты", "")
        self.assertIn("ГГГГ-ММ-ДД", s["error"])
        self.assertEqual(s["rows"], [])

    def test_delete_by_index(self):
        self.api.ledger.add(date(2026, 12, 1), Decimal("100"), "Продукты")
        self.api.ledger.add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        s = self.api.delete(0)
        self.assertEqual(len(s["rows"]), 1)
        self.assertEqual(s["total"], "50.00")
        self.assertEqual(s["rows"][0][2], "Транспорт")

    def test_bars_scale_to_biggest_category(self):
        self.api.ledger.add(date(2026, 12, 1), Decimal("200"), "Продукты")
        self.api.ledger.add(date(2026, 12, 2), Decimal("50"), "Транспорт")
        bars = {name: ratio for name, _, ratio in self.api.state()["bars"]}
        self.assertEqual(bars["Продукты"], 1.0)
        self.assertEqual(bars["Транспорт"], 0.25)
        self.assertEqual(bars["Дом"], 0.0)

    def test_state_is_json_serializable(self):
        # pywebview передаёт результат в JavaScript как JSON: объекты Decimal туда не попадают
        self.api.add("2026-12-10", "7,5", "Прочее", "проверка")
        json.dumps(self.api.state())


if __name__ == "__main__":
    unittest.main()
