class Countdown:
    """Обратный отсчёт без интерфейса: считает секунды и форматирует время."""

    def __init__(self, seconds: int = 60):
        self.total = seconds
        self.left = seconds
        self.running = False

    def start(self):
        if self.left > 0:
            self.running = True

    def pause(self):
        self.running = False

    def reset(self, seconds: int | None = None):
        if seconds is not None:
            self.total = seconds
        self.left = self.total
        self.running = False

    def tick(self):
        """Вызывается раз в секунду. Возвращает True, если отсчёт закончился."""
        if self.running and self.left > 0:
            self.left -= 1
            if self.left == 0:
                self.running = False
                return True
        return False

    def text(self) -> str:
        minutes, seconds = divmod(self.left, 60)
        return f"{minutes:02d}:{seconds:02d}"
