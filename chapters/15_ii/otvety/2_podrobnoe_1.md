### Файл logic.py

```python
# logic.py
"""Логика трекера расходов без зависимостей от PySide6."""

import json
import os
from datetime import date
from decimal import Decimal, InvalidOperation


def parse_amount(text: str) -> Decimal:
    """Парсит строку в Decimal.

    Принимает: '1250.5', '1250,50', '1 250,50' (неразрывный пробел).
    Отвергает: пустую строку, буквы, ноль, отрицательное число,
    'nan', 'inf', больше двух знаков после запятой.
    """
    if not isinstance(text, str):
        raise ValueError("Аргумент должен быть строкой.")

    stripped = text.strip()
    if not stripped:
        raise ValueError("Сумма не может быть пустой.")

    # Замена неразрывного пробела и запятой на точку
    cleaned = stripped.replace("\u202f", "").replace("\u00a0", "").replace(",", ".")
    # Удаляем обычные пробелы (тысячи разделители уже удалились выше, но на всякий случай)
    # Оставляем только одну точку для разделителя
    # Сначала убираем все пробелы, так как '1 250' уже заменен на '1250' или оставлен как есть?
    # В требованиях: '1 250,50' -> должны принять.
    # Значит, нужно удалить пробелы, которые являются разделителями тысяч, но оставить тот, что перед запятой, если он есть.
    # Логика: удаляем все пробелы, затем заменяем запятую на точку.
    # '1 250,50' -> '1250.50' - сработает.
    # '1250.5' -> '1250.5' - сработает.
    # '1250,50' -> '1250.50' - сработает.

    # Давайте сделаем это аккуратно:
    # 1. Удаляем неразрывные пробелы (U+202F) и обычные пробелы (U+00A0), и просто пробелы, если они внутри числа для разряда.
    # Но '1 250' подразумевает пробел между цифрами.
    # Если просто удалим все пробелы, '1 250,50' станет '1250,50'.
    # Тогда replace(',', '.') даст '1250.50'. Это правильно.

    # Удаляем все пробелы
    no_space = cleaned.replace(" ", "").replace("\t", "").replace("\n", "")
    # Теперь заменили запятую на точку
    normalized = no_space.replace(",", ".")

    # Проверка на повторяющиеся точки
    if normalized.count(".") > 1:
        raise ValueError("Некорректный формат числа: слишком много точек.")

    # Проверка на пустую строку после очистки
    if not normalized:
        raise ValueError("Сумма не может быть пустой.")

    try:
        val = Decimal(normalized)
    except InvalidOperation:
        raise ValueError("Сумма содержит недопустимые символы.")

    # Проверка знака
    if val <= 0:
        # Проверяем специальные значения nan и inf, так как Decimal их принимает, но нам нужно отвергнуть
        if val.is_nan():
            raise ValueError("Сумма не может быть 'NaN'.")
        if val.is_infinite():
            raise ValueError("Сумма не может быть бесконечностью.")
        raise ValueError("Сумма должна быть положительным числом.")

    # Проверка знаков после запятой
    # Decimal сохраняет точность. Проверяем, не более 2 знаков.
    # Вычисляем количество знаков после запятой, умножив на 100 и проверив остаток от деления на 1?
    # Проще: превратить в строку или использовать quantize.
    # Если val * 100 != val quantized до 2х знаков, значит знаков больше 2.
    # Но проще проверить через относительную ошибку или строку.
    # decimal.AsTuple дает exponent и digits.
    # Например Decimal('1.50') AsTuple -> Decimal('150'), exp -2 -> 2 знака.
    # Decimal('1.5') AsTuple -> Decimal('15'), exp -1 -> 1 знак.
    # Decimal('1.500') AsTuple -> Decimal('1500'), exp -3 -> 3 знака.
    sign, digits, exponent = val.as_tuple()
    # digits - это кортеж цифр. exponent - показатель степени.
    # Количество знаков после запятой = max(0, -exponent) если exponent отрицательный.
    # Если exponent >= 0, то знаков после запятой нет (0).
    frac_digits = -exponent if exponent < 0 else 0
    if frac_digits > 2:
        raise ValueError("Сумма не может иметь больше двух знаков после запятой.")

    return val


class Ledger:
    """Журнал расходов."""

    def __init__(self, items=None):
        if items is None:
            self.items = []
        else:
            self.items = items

    def add(self, day: date, amount: Decimal, category: str, note: str = ""):
        """Добавляет запись."""
        if not isinstance(amount, Decimal):
            raise TypeError("Сумма должна быть Decimal.")
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Категория должна быть непустой строкой.")
        item = {
            "day": day.isoformat(),
            "amount": amount,
            "category": category,
            "note": note,
        }
        self.items.append(item)

    def remove(self, index: int):
        """Удаляет запись по индексу."""
        if index < 0 or index >= len(self.items):
            raise IndexError("Индекс вне диапазона.")
        del self.items[index]

    def total(self) -> Decimal:
        """Возвращает общую сумму."""
        total = Decimal("0")
        for item in self.items:
            total += item["amount"]
        return total