DAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]


class HabitTracker:
    """Привычки и отметки по дням недели. Без интерфейса."""

    def __init__(self):
        self.habits = {}  # название -> список из 7 булевых значений

    def add(self, name: str) -> bool:
        name = name.strip()
        if not name or name in self.habits:
            return False
        self.habits[name] = [False] * len(DAYS)
        return True

    def remove(self, name: str) -> None:
        del self.habits[name]

    def toggle(self, name: str, day: int) -> None:
        if not 0 <= day < len(DAYS):
            raise IndexError("День недели от 0 (Пн) до 6 (Вс)")
        self.habits[name][day] = not self.habits[name][day]

    def progress(self, name: str) -> float:
        """Доля выполненных дней недели от 0 до 1."""
        marks = self.habits[name]
        return sum(marks) / len(marks)
