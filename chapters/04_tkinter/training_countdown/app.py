import tkinter as tk
from countdown import Countdown


class TimerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Таймер")
        self.geometry("300x230")
        self.model = Countdown(60)
        self.job = None  # идентификатор запланированного after-вызова

        self.display = tk.Label(self, text=self.model.text(), font=("Arial", 36))
        self.display.pack(pady=12)

        row = tk.Frame(self)
        row.pack()
        tk.Label(row, text="Секунд:").pack(side="left")
        self.seconds_entry = tk.Entry(row, width=6)
        self.seconds_entry.insert(0, "60")
        self.seconds_entry.pack(side="left", padx=4)
        tk.Button(row, text="Установить", command=self.set_seconds).pack(side="left")

        buttons = tk.Frame(self)
        buttons.pack(pady=10)
        tk.Button(buttons, text="Старт", width=8, command=self.start).pack(side="left", padx=3)
        tk.Button(buttons, text="Пауза", width=8, command=self.pause).pack(side="left", padx=3)
        tk.Button(buttons, text="Сброс", width=8, command=self.reset).pack(side="left", padx=3)

        self.status = tk.Label(self, text="")
        self.status.pack()

    def show(self):
        self.display.config(text=self.model.text())

    def start(self):
        if self.model.left == 0:
            return
        self.model.start()
        if self.job is None:
            self.schedule()

    def schedule(self):
        # after(1000, функция) вызывает функцию через секунду, не блокируя окно
        self.job = self.after(1000, self.on_tick)

    def on_tick(self):
        self.job = None
        finished = self.model.tick()
        self.show()
        if finished:
            self.status.config(text="Время вышло!")
        elif self.model.running:
            self.schedule()

    def pause(self):
        self.model.pause()
        self.cancel_job()

    def reset(self):
        self.cancel_job()
        self.model.reset()
        self.status.config(text="")
        self.show()

    def set_seconds(self):
        try:
            seconds = int(self.seconds_entry.get())
        except ValueError:
            self.status.config(text="Введите целое число")
            return
        if seconds <= 0:
            self.status.config(text="Число должно быть больше нуля")
            return
        self.cancel_job()
        self.model.reset(seconds)
        self.status.config(text="")
        self.show()

    def cancel_job(self):
        # Отменяем запланированный вызов, чтобы он не сработал лишний раз
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None


if __name__ == "__main__":
    TimerApp().mainloop()
