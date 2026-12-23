"""Достаёт из ответа модели первый блок кода и сохраняет его в файл без правок.

Использование:  python vynut.py otvety/2a_logika_1.md proba/logic.py
"""
import re
import sys
from pathlib import Path


def code_block(answer: str) -> str:
    match = re.search(r"```(?:python|py)?\n(.*?)(?:```|\Z)", answer, re.S)
    return match.group(1) if match else answer


if __name__ == "__main__":
    source, target = map(Path, sys.argv[1:3])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(code_block(source.read_text(encoding="utf-8")), encoding="utf-8")
    print(target)
