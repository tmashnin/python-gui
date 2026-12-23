import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
from tips import split_bill


class TipsApp(toga.App):
    def startup(self):
        self.bill = toga.NumberInput(min=0, max=1_000_000, step=50, value=1000, style=Pack(flex=1))
        self.people = toga.NumberInput(min=1, max=50, step=1, value=2, style=Pack(flex=1))
        self.percent = toga.Slider(min=0, max=30, value=10, on_change=self.update, style=Pack(flex=1))
        self.percent_label = toga.Label("Чаевые: 10%", style=Pack(margin_top=4))
        self.round_up = toga.Switch("Округлять сумму на человека вверх", on_change=self.update,
                                    style=Pack(margin_top=8))
        self.result = toga.Label("", style=Pack(margin_top=12, font_size=14))
        button = toga.Button("Посчитать", on_press=self.update, style=Pack(margin_top=10))

        def row(label, widget):
            return toga.Box(children=[toga.Label(label, style=Pack(width=110)), widget],
                            style=Pack(direction=ROW, margin_bottom=6))

        box = toga.Box(
            children=[
                row("Счёт, ₽:", self.bill),
                row("Людей:", self.people),
                self.percent_label,
                self.percent,
                self.round_up,
                button,
                self.result,
            ],
            style=Pack(direction=COLUMN, margin=16),
        )
        self.main_window = toga.MainWindow(title="Калькулятор чаевых", size=(420, 380))
        self.main_window.content = box
        self.main_window.show()
        self.update(None)

    def update(self, widget):
        # Ползунок обновляет подпись сразу, остальное считается по кнопке или по изменению
        percent = round(self.percent.value)
        self.percent_label.text = f"Чаевые: {percent}%"
        # Проверяем None явно: 0 человек — это ошибка, а не «значение не задано»
        bill = float(self.bill.value) if self.bill.value is not None else 0.0
        people = int(self.people.value) if self.people.value is not None else 1
        try:
            s = split_bill(bill, percent, people, self.round_up.value)
        except ValueError as error:
            self.result.text = str(error)
            return
        self.result.text = (f"Чаевые: {s.tip:.2f} ₽\n"
                            f"Итого: {s.total:.2f} ₽\n"
                            f"На человека: {s.per_person:.2f} ₽")


def main():
    return TipsApp("Tips", "org.example.tips")


if __name__ == "__main__":
    main().main_loop()
