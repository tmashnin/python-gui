import sys
import random
sys.path.insert(0, ".")
from game import GuessGame

g = GuessGame(1, 10, rng=random.Random(1))
secret = g.secret
assert g.guess(0) == "Число должно быть от 1 до 10"
assert g.attempts == 0               # неверный диапазон не считается попыткой
wrong = 1 if secret != 1 else 2
assert g.guess(wrong) in ("Загаданное число больше", "Загаданное число меньше")
assert g.attempts == 1
assert g.guess(secret) == "Угадали! Всего попыток: 2"
assert g.guess(5) == "Игра окончена. Начните новую"
g.new_game()
assert g.attempts == 0 and g.finished is False
print("game logic OK")

import os
os.environ.setdefault("KIVY_NO_ARGS", "1")
from main import GuessApp
app = GuessApp()
root = app.build()
root.game = GuessGame(1, 100, rng=random.Random(5))
secret = root.game.secret
root.entry.text = str(secret + 1) if secret < 100 else str(secret - 1)
root.submit()
assert root.hint.text == "Загаданное число меньше" or root.hint.text == "Загаданное число больше"
assert root.counter.text == "Попыток: 1", root.counter.text
assert root.entry.text == ""
root.submit()
assert root.hint.text == "Введите число"
root.restart()
assert root.counter.text == "Попыток: 0"
print("guess gui OK")
