"""Логика трекера для окна, которое написал ИИ: та же, что во всех главах книги."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared"))
from expenses import Expense, Ledger, parse_amount  # noqa: E402, F401
