import sys
sys.path.insert(0, ".")
from units import convert, format_result

assert round(convert(1, "м", "фут"), 4) == 3.2808
assert round(convert(1, "миля", "км"), 3) == 1.609
assert round(convert(12, "дюйм", "фут"), 9) == 1.0
assert convert(5, "см", "см") == 5
assert format_result(3.2808398950131) == "3.28084"
assert format_result(0) == "0"
try:
    convert(1, "ярд", "м")
    raise SystemExit("нет ошибки для неизвестной единицы")
except KeyError:
    pass
print("units logic OK")

from app import ConverterApp
app = ConverterApp()
app.value.insert(0, "2,5")
app.source.set("км")
app.target.set("м")
app.calculate()
assert app.result.cget("text") == "2.5 км = 2500 м", app.result.cget("text")
app.value.delete(0, "end")
app.value.insert(0, "abc")
app.calculate()
assert app.result.cget("text") == "Введите число"
app.destroy()
print("converter gui OK")
