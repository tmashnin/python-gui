"""Приёмка logic.py: проверки написаны по заданию, а не по ответу модели.

Использование:  python priemka_logic.py [ПАПКА]
По умолчанию проверяется папка okno (в папке лежит logic.py)
"""
import json
import sys
import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

FOLDER = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "okno")
sys.path.insert(0, str(FOLDER.resolve()))
import logic  # noqa: E402

DAY = date(2026, 3, 1)
CHECKS = []


def check(title):
    def add(func):
        CHECKS.append((title, func))
        return func
    return add


def temp(name="expenses.json"):
    return Path(tempfile.mkdtemp()) / name


def filled():
    ledger = logic.Ledger()
    ledger.add(DAY, Decimal("0.10"), "Продукты", "хлеб")
    ledger.add(DAY, Decimal("0.20"), "Дом")
    return ledger


for text in ("1250.5", "1250,50", "1 250,50", "1\u00a0250,50"):
    @check(f"сумма {text!r} принята")
    def _(text=text):
        value = logic.parse_amount(text)
        assert isinstance(value, Decimal) and value == Decimal("1250.5"), value

for text in ("", "abc", "0", "-5", "nan", "inf", "1.234"):
    @check(f"сумма {text!r} отвергнута с ValueError")
    def _(text=text):
        try:
            value = logic.parse_amount(text)
        except ValueError as err:
            assert any("а" <= c.lower() <= "я" for c in str(err)), f"нет русского текста: {err}"
        else:
            raise AssertionError(f"принята как {value}")


@check("0,10 + 0,20 = 0,30")
def _():
    assert filled().total() == Decimal("0.30")


@check("итог пустого журнала — Decimal")
def _():
    total = logic.Ledger().total()
    assert isinstance(total, Decimal) and total == 0, repr(total)


@check("remove удаляет нужную запись")
def _():
    ledger = filled()
    ledger.remove(0)
    assert [e.category for e in ledger.items] == ["Дом"]


@check("запись и чтение возвращают то же самое")
def _():
    path, ledger = temp(), filled()
    ledger.save(path)
    again = logic.Ledger.open(path)
    first = again.items[0]
    assert (first.day, first.amount, first.category, first.note) == (DAY, Decimal("0.10"), "Продукты", "хлеб")
    assert isinstance(first.day, date) and isinstance(first.amount, Decimal)


@check("в JSON сумма строкой, кириллица читается")
def _():
    path = temp()
    filled().save(path)
    text = path.read_text(encoding="utf-8")
    assert "Продукты" in text and '"0.10"' in text, text
    json.loads(text)


@check("нет файла — журнал пустой")
def _():
    assert logic.Ledger.open(temp()).items == []


for title, content in (("оборванный JSON", '[{"day": "2026-'), ("JSON другого вида", '{"a": 1}'),
                       ("запись без суммы", '[{"day": "2026-03-01"}]'), ("сумма «abc»", '[{"day": "2026-03-01", "amount": "abc", "category": "Дом", "note": ""}]')):
    @check(f"повреждённый файл ({title}): копия цела, журнал пустой")
    def _(content=content):
        path = temp()
        path.write_text(content, encoding="utf-8")
        ledger = logic.Ledger.open(path)
        assert ledger.items == [], ledger.items
        copies = [p for p in path.parent.iterdir() if p != path]
        assert copies and copies[0].read_text(encoding="utf-8") == content, "копии файла нет"


failed = 0
for title, func in CHECKS:
    try:
        func()
    except Exception as err:
        failed += 1
        print(f"НЕТ  {title}: {type(err).__name__}: {err}")
    else:
        print(f"да   {title}")
print(f"\nПройдено {len(CHECKS) - failed} из {len(CHECKS)}")
sys.exit(1 if failed else 0)
