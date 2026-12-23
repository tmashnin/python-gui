"""Советчик по выбору GUI-библиотеки по требованиям.

Это учебная эвристика, а не окончательный ответ: каждая библиотека получает
очки за совпавшие признаки, побеждает набравшая больше всего.
"""

# Порядок важен: при равном количестве очков выше та, что стоит раньше.
LIBRARIES = {
    "PySide6":        {"pro", "qt", "lgpl"},
    "PyQt6":          {"pro", "qt"},
    "Tkinter":        {"no_install", "simple"},
    "customtkinter":  {"simple", "modern"},
    "wxPython":       {"native"},
    "Kivy":           {"mobile", "touch"},
    "Dear PyGui":     {"charts", "tools"},
    "FreeSimpleGUI":  {"simple", "lgpl"},
    "Flet":           {"mobile", "web", "modern"},
    "Toga":           {"native", "beeware"},
    "pywebview":      {"web", "html"},
}

KNOWN_NEEDS = {"pro", "qt", "lgpl", "no_install", "simple", "modern", "native",
               "mobile", "touch", "charts", "tools", "web", "html", "beeware"}


def recommend(needs: set[str]) -> list[tuple[str, int, set[str]]]:
    """Возвращает список (библиотека, очки, совпавшие признаки) от лучшей к худшей."""
    unknown = needs - KNOWN_NEEDS
    if unknown:
        raise ValueError(f"Неизвестные требования: {sorted(unknown)}")
    result = []
    for name, tags in LIBRARIES.items():
        matched = tags & needs
        result.append((name, len(matched), matched))
    # sorted устойчива: при равных очках порядок из LIBRARIES сохраняется
    result.sort(key=lambda item: -item[1])
    return result


def describe(needs: set[str], top: int = 3) -> str:
    lines = []
    for name, score, matched in recommend(needs)[:top]:
        reason = ", ".join(sorted(matched)) if matched else "нет совпадений"
        lines.append(f"{name}: {score} очк. ({reason})")
    return "\n".join(lines)


if __name__ == "__main__":
    print("Введите требования через запятую, например: mobile, touch")
    print("Доступно:", ", ".join(sorted(KNOWN_NEEDS)))
    raw = input("> ")
    needs = {part.strip() for part in raw.split(",") if part.strip()}
    try:
        print(describe(needs))
    except ValueError as err:
        print("Ошибка:", err)
