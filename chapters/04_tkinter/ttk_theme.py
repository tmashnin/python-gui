"""Пример из раздела 4.7: та же программа-счётчик, но на ttkbootstrap (нужен пакет ttkbootstrap)."""
import ttkbootstrap as ttk
from ttkbootstrap.constants import PRIMARY, SUCCESS, DANGER


class ThemeDemo(ttk.Window):
    def __init__(self):
        super().__init__(title="ttkbootstrap", themename="flatly", size=(360, 220))
        self.count = 0

        self.label = ttk.Label(self, text="0", font=("Arial", 24), bootstyle=PRIMARY)
        self.label.pack(pady=16)

        row = ttk.Frame(self)
        row.pack()
        ttk.Button(row, text="-1", bootstyle=DANGER, width=8, command=lambda: self.change(-1)).pack(side="left", padx=4)
        ttk.Button(row, text="Сброс", bootstyle=SUCCESS, width=8, command=self.reset).pack(side="left", padx=4)
        ttk.Button(row, text="+1", bootstyle=PRIMARY, width=8, command=lambda: self.change(1)).pack(side="left", padx=4)

    def change(self, delta):
        self.count += delta
        self.label.configure(text=str(self.count))

    def reset(self):
        self.count = 0
        self.label.configure(text="0")


if __name__ == "__main__":
    ThemeDemo().mainloop()
