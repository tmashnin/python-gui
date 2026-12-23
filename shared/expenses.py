"""Логика трекера расходов. Без GUI: одна и та же во всех главах книги.

Деньги хранятся как Decimal, а не float: 0.1 + 0.2 во float даёт 0.30000000000000004.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

# Верхний предел суммы: защищает от опечаток и от переполнения при округлении
MAX_AMOUNT = Decimal("999999999.99")

CATEGORIES = ("Продукты", "Транспорт", "Дом", "Развлечения", "Здоровье", "Прочее")


class ExpenseError(ValueError):
    """Ошибка данных расхода: неверная сумма, дата или категория."""


def parse_amount(text: str) -> Decimal:
    """Превращает «1 250,50» или «1250.5» в Decimal. Сумма должна быть больше нуля."""
    # split() убирает любые пробелы, в том числе неразрывные из скопированных чисел
    cleaned = "".join(text.split()).replace(",", ".")
    try:
        value = Decimal(cleaned)
    except InvalidOperation as err:
        raise ExpenseError(f"Не число: {text!r}") from err
    if not value.is_finite() or value <= 0:
        raise ExpenseError("Сумма должна быть больше нуля")
    if value > MAX_AMOUNT:
        raise ExpenseError(f"Сумма не должна превышать {MAX_AMOUNT}")
    # Копейки: не больше двух знаков после запятой
    if value != value.quantize(Decimal("0.01")):
        raise ExpenseError("Не больше двух знаков после запятой")
    return value.quantize(Decimal("0.01"))


def parse_date(text: str) -> date:
    """Дата в формате ГГГГ-ММ-ДД."""
    try:
        return date.fromisoformat(text.strip())
    except ValueError as err:
        raise ExpenseError(f"Дата должна быть в формате ГГГГ-ММ-ДД: {text!r}") from err


@dataclass(frozen=True)
class Expense:
    day: date
    amount: Decimal
    category: str
    note: str = ""

    def __post_init__(self):
        if self.amount <= 0:
            raise ExpenseError("Сумма должна быть больше нуля")
        if not self.category.strip():
            raise ExpenseError("Не указана категория")


@dataclass
class Ledger:
    """Список расходов с итогами. Порядок записей сохраняется."""
    items: list[Expense] = field(default_factory=list)

    def add(self, day: date, amount: Decimal, category: str, note: str = "") -> Expense:
        expense = Expense(day, amount, category.strip(), note.strip())
        self.items.append(expense)
        return expense

    def remove(self, index: int) -> Expense:
        return self.items.pop(index)

    def total(self) -> Decimal:
        return sum((e.amount for e in self.items), Decimal("0.00"))

    def total_by_category(self) -> dict[str, Decimal]:
        result: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
        for e in self.items:
            result[e.category] += e.amount
        # Сортировка по убыванию суммы, при равенстве — по названию
        return dict(sorted(result.items(), key=lambda kv: (-kv[1], kv[0])))

    def month(self, year: int, month: int) -> list[Expense]:
        return [e for e in self.items if e.day.year == year and e.day.month == month]

    def total_by_month(self) -> dict[str, Decimal]:
        """Итог по месяцам в формате ГГГГ-ММ, по возрастанию."""
        result: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
        for e in self.items:
            result[f"{e.day.year:04d}-{e.day.month:02d}"] += e.amount
        return dict(sorted(result.items()))

    def save(self, path: str | Path) -> None:
        data = [
            {**asdict(e), "day": e.day.isoformat(), "amount": str(e.amount)}
            for e in self.items
        ]
        Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Ledger":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        ledger = cls()
        for row in raw:
            ledger.items.append(Expense(
                day=parse_date(row["day"]),
                amount=parse_amount(row["amount"]),
                category=row["category"],
                note=row.get("note", ""),
            ))
        return ledger

    @classmethod
    def open(cls, path: str | Path) -> "Ledger":
        """Загружает журнал при запуске программы и не падает на повреждённом файле.

        Нет файла — журнал пустой. Файл не читается — он переименовывается
        в expenses.broken.json, чтобы данные не затёрлись, и журнал тоже пустой.
        """
        path = Path(path)
        if not path.exists():
            return cls()
        try:
            return cls.load(path)
        except (ValueError, KeyError, TypeError, AttributeError) as err:
            backup = path.with_suffix(".broken.json")
            number = 2
            while backup.exists():
                backup = path.with_suffix(f".broken{number}.json")
                number += 1
            path.rename(backup)
            print(f"Файл {path} повреждён: {err!r}. Он сохранён как {backup}", file=sys.stderr)
            return cls()
