import random


class GuessGame:
    """Игра «Угадай число» без интерфейса."""

    def __init__(self, low: int = 1, high: int = 100, rng=None):
        self.low = low
        self.high = high
        self.rng = rng or random.Random()
        self.new_game()

    def new_game(self):
        self.secret = self.rng.randint(self.low, self.high)
        self.attempts = 0
        self.finished = False

    def guess(self, number: int) -> str:
        """Возвращает подсказку: «больше», «меньше» или «угадал»."""
        if self.finished:
            return "Игра окончена. Начните новую"
        if not self.low <= number <= self.high:
            return f"Число должно быть от {self.low} до {self.high}"
        self.attempts += 1
        if number == self.secret:
            self.finished = True
            return f"Угадали! Всего попыток: {self.attempts}"
        return "Загаданное число больше" if number < self.secret else "Загаданное число меньше"
