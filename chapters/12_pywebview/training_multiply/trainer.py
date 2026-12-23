import random


class Trainer:
    """Тренажёр таблицы умножения. Без интерфейса."""

    def __init__(self, max_factor: int = 9, rng=None):
        self.max_factor = max_factor
        self.rng = rng or random.Random()
        self.a = self.b = 0
        self.correct = 0
        self.total = 0
        self.new_question()

    def new_question(self) -> dict:
        self.a = self.rng.randint(2, self.max_factor)
        self.b = self.rng.randint(2, self.max_factor)
        return {"a": self.a, "b": self.b}

    def check(self, answer: str) -> dict:
        """Проверяет ответ пользователя. Пустой или нечисловой ответ не засчитывается."""
        text = answer.strip()
        if not text.lstrip("-").isdigit():
            return {"ok": None, "message": "Введите целое число", "score": self.score()}
        self.total += 1
        ok = int(text) == self.a * self.b
        if ok:
            self.correct += 1
            message = "Верно!"
        else:
            message = f"Неверно: {self.a} × {self.b} = {self.a * self.b}"
        return {"ok": ok, "message": message, "score": self.score()}

    def score(self) -> str:
        return f"{self.correct} из {self.total}"
