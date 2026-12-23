import sys
sys.path.insert(0, ".")
from chooser import recommend, describe, LIBRARIES

# Без требований первая в списке та, что стоит первой в LIBRARIES
assert recommend(set())[0][0] == "PySide6"
assert all(score == 0 for _, score, _ in recommend(set()))

# Одна точная потребность
assert recommend({"charts"})[0][0] == "Dear PyGui"
assert recommend({"no_install"})[0][0] == "Tkinter"
assert recommend({"native"})[0][0] == "wxPython"

# Две библиотеки с одинаковым признаком
top_mobile = {name for name, _, _ in recommend({"mobile"})[:2]}
assert top_mobile == {"Kivy", "Flet"}, top_mobile

# Веб-интерфейс: pywebview совпадает по двум признакам, Flet — по одному
ranking = recommend({"web", "html"})
assert ranking[0][0] == "pywebview" and ranking[0][1] == 2
assert [n for n, s, _ in ranking if s == 1][0] == "Flet"

# Совпадения перечислены
name, score, matched = recommend({"mobile", "touch"})[0]
assert name == "Kivy" and score == 2 and matched == {"mobile", "touch"}

# Неизвестный признак — ошибка, а не молчаливый результат
try:
    recommend({"магия"})
    raise SystemExit("нет ошибки для неизвестного признака")
except ValueError:
    pass

assert len(LIBRARIES) == 11
text = describe({"charts"}, top=1)
assert text.startswith("Dear PyGui: 1 очк."), text
print("chooser logic OK")
