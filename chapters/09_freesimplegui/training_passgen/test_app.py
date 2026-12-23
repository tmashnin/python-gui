import sys
import string
sys.path.insert(0, ".")
from passgen import generate, entropy_bits, strength, build_pool

# Пароли содержат нужные наборы символов
for _ in range(200):
    p = generate(8, upper=True, digits=True, symbols=True)
    assert len(p) == 8
    assert any(c in string.ascii_lowercase for c in p)
    assert any(c in string.ascii_uppercase for c in p)
    assert any(c in string.digits for c in p)
    assert any(c in "!@#$%^&*-_=+?" for c in p)

p = generate(10, upper=False, digits=False, symbols=False)
assert len(p) == 10 and set(p) <= set(string.ascii_lowercase)
assert len({generate(12) for _ in range(50)}) == 50   # пароли не повторяются
try:
    generate(3)
    raise SystemExit("нет ошибки для короткого пароля")
except ValueError:
    pass
try:
    generate(3, upper=True, digits=True)
    raise SystemExit("нет ошибки для короткого набора")
except ValueError:
    pass
assert build_pool(False, False, False) == string.ascii_lowercase
import math
assert abs(entropy_bits(10, False, False, False) - 10 * math.log2(26)) < 1e-9
assert strength(30) == "слабый" and strength(50) == "средний" and strength(90) == "надёжный"
print("passgen logic OK")

from app import make_window, describe
window = make_window()
values = {"-LENGTH-": 16, "-UPPER-": True, "-DIGITS-": True, "-SYMBOLS-": False}
password = describe(window, values)
assert len(password) == 16
assert window["-PASSWORD-"].get() == password
assert window["-STRENGTH-"].get().startswith("Стойкость: "), window["-STRENGTH-"].get()
window.close()
print("passgen gui OK")
