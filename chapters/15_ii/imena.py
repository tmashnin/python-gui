"""Ищет в программе имена, которых нет в установленной версии библиотеки.

Использование:  python imena.py app.py flet ft
Последний аргумент — короткое имя, под которым библиотека импортирована.
Программа не запускается, поэтому параметры функций так не проверить.
"""
import importlib
import re
import sys
from pathlib import Path


def missing(source: str, module_name: str, alias: str) -> list[str]:
    module = importlib.import_module(module_name)
    names = set(re.findall(rf"\b{re.escape(alias)}\.([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)", source))
    absent = []
    for name in sorted(names):
        value = module
        for part in name.split("."):
            try:
                value = getattr(value, part)
            except AttributeError:
                absent.append(f"{alias}.{name}")
                break
    return absent


if __name__ == "__main__":
    file, module_name, alias = sys.argv[1:4]
    absent = missing(Path(file).read_text(encoding="utf-8"), module_name, alias)
    print("\n".join(absent) or "Все имена найдены")
    sys.exit(1 if absent else 0)
