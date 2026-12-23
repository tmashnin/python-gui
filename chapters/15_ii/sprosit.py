"""Отправляет задание модели и сохраняет ответ без правок.

Использование:
    python sprosit.py ОТВЕТ ЗАДАНИЕ                       новый разговор
    python sprosit.py ОТВЕТ ЗАДАНИЕ ПРОШЛЫЙ_ОТВЕТ ЗАДАНИЕ_2   продолжение разговора

Файлы после первого чередуются: вопрос, ответ модели, следующий вопрос.
Адрес, имя модели и ключ задаются переменными AI_URL, AI_MODEL и AI_KEY. Подойдёт любой
сервис с интерфейсом в стиле OpenAI. Ответы модели каждый раз могут быть другими.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

URL = os.environ.get("AI_URL", "https://text.pollinations.ai/openai")
MODEL = os.environ.get("AI_MODEL", "openai")


def ask(texts: list[str]) -> tuple[str, str, bool]:
    """Возвращает ответ, имя модели и признак того, что ответ обрезан."""
    roles = ("user", "assistant")
    messages = [{"role": roles[i % 2], "content": text} for i, text in enumerate(texts)]
    body = json.dumps({"model": MODEL, "messages": messages}).encode("utf-8")
    headers = {"Content-Type": "application/json", "User-Agent": "python-gui-book"}
    if key := os.environ.get("AI_KEY"):
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(URL, body, headers)
    with urllib.request.urlopen(request, timeout=300) as response:
        data = json.load(response)
    choice = data["choices"][0]
    return choice["message"]["content"], data["model"], choice.get("finish_reason") == "length"


if __name__ == "__main__":
    target, *sources = map(Path, sys.argv[1:])
    try:
        answer, model, cut = ask([p.read_text(encoding="utf-8") for p in sources])
    except urllib.error.HTTPError as err:  # лимит запросов, неверный ключ, сбой сервиса
        sys.exit(f"Сервис ответил {err.code}: {err.read().decode('utf-8', 'replace')[:300]}")
    target.write_text(answer, encoding="utf-8")
    print(f"{target}: {len(answer)} знаков, модель {model}")
    if cut:
        print("Внимание: сервис обрезал ответ по длине")
