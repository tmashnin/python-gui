import contextlib
import io
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from expenses import ExpenseError, Ledger, parse_amount, parse_date


class ParseAmountTests(unittest.TestCase):
    def test_comma_and_spaces(self):
        self.assertEqual(parse_amount("1 250,5"), Decimal("1250.50"))

    def test_dot(self):
        self.assertEqual(parse_amount("99.9"), Decimal("99.90"))

    def test_zero_and_negative_rejected(self):
        for bad in ("0", "-5"):
            with self.assertRaises(ExpenseError):
                parse_amount(bad)

    def test_not_a_number(self):
        with self.assertRaises(ExpenseError):
            parse_amount("abc")

    def test_too_many_digits(self):
        with self.assertRaises(ExpenseError):
            parse_amount("1.234")

    def test_huge_amount_rejected(self):
        # Раньше такие суммы вызывали decimal.InvalidOperation и роняли трекер
        for bad in ("1" * 27, "1e30", "1000000000"):
            with self.assertRaises(ExpenseError):
                parse_amount(bad)
        self.assertEqual(parse_amount("999999999.99"), Decimal("999999999.99"))

    def test_non_breaking_spaces(self):
        for space in ("\u00a0", "\u202f"):
            self.assertEqual(parse_amount(f"1{space}250,50"), Decimal("1250.50"))


class ParseDateTests(unittest.TestCase):
    def test_iso(self):
        self.assertEqual(parse_date("2026-03-07"), date(2026, 3, 7))

    def test_wrong_format(self):
        with self.assertRaises(ExpenseError):
            parse_date("07.03.2026")


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.add(date(2026, 1, 5), Decimal("100.10"), "Продукты")
        self.ledger.add(date(2026, 1, 9), Decimal("50.20"), "Транспорт", "метро")
        self.ledger.add(date(2026, 2, 1), Decimal("200.00"), "Продукты")

    def test_total_is_exact(self):
        # Во float здесь получилась бы погрешность
        self.assertEqual(self.ledger.total(), Decimal("350.30"))

    def test_by_category_sorted_desc(self):
        result = self.ledger.total_by_category()
        self.assertEqual(list(result), ["Продукты", "Транспорт"])
        self.assertEqual(result["Продукты"], Decimal("300.10"))

    def test_by_month(self):
        self.assertEqual(self.ledger.total_by_month(), {
            "2026-01": Decimal("150.30"),
            "2026-02": Decimal("200.00"),
        })

    def test_month_filter(self):
        self.assertEqual(len(self.ledger.month(2026, 1)), 2)

    def test_remove(self):
        removed = self.ledger.remove(1)
        self.assertEqual(removed.category, "Транспорт")
        self.assertEqual(self.ledger.total(), Decimal("300.10"))

    def test_empty_category_rejected(self):
        with self.assertRaises(ExpenseError):
            self.ledger.add(date(2026, 1, 1), Decimal("1"), "   ")

    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "exp.json"
            self.ledger.save(path)
            loaded = Ledger.load(path)
        self.assertEqual(loaded.items, self.ledger.items)
        self.assertEqual(loaded.total(), Decimal("350.30"))

    def test_open_without_file_gives_empty_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(Ledger.open(Path(d) / "expenses.json").items, [])

    def test_open_keeps_broken_file(self):
        broken = ('[{"day": ', '[{"day": "2026-12-19"}]', '[1]', '{}x',
                  '[{"day": "2026-12-19", "amount": 5, "category": "Дом"}]')
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "expenses.json"
            for text in broken:
                path.write_text(text, encoding="utf-8")
                with contextlib.redirect_stderr(io.StringIO()) as output:
                    self.assertEqual(Ledger.open(path).items, [])
                self.assertIn("повреждён", output.getvalue())
                self.assertFalse(path.exists())
            # Каждая испорченная копия сохранена под своим именем
            saved = {p.read_text(encoding="utf-8") for p in Path(d).glob("expenses.broken*.json")}
        self.assertEqual(saved, set(broken))


if __name__ == "__main__":
    unittest.main()
