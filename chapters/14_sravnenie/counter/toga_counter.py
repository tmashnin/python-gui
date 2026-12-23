import toga
from toga.style import Pack
from toga.style.pack import CENTER, COLUMN, ROW


class CounterApp(toga.App):
    def startup(self):
        self.count = 0
        self.label = toga.Label("0", style=Pack(font_size=24, text_align=CENTER, margin_bottom=10))
        buttons = toga.Box(
            children=[
                toga.Button("-1", on_press=self.minus, style=Pack(margin_right=6, width=70)),
                toga.Button("Сброс", on_press=self.reset, style=Pack(margin_right=6, width=70)),
                toga.Button("+1", on_press=self.plus, style=Pack(width=70)),
            ],
            style=Pack(direction=ROW, margin=0),
        )
        box = toga.Box(children=[self.label, buttons], style=Pack(direction=COLUMN, margin=16))
        self.main_window = toga.MainWindow(title="Счётчик", size=(260, 150))
        self.main_window.content = box
        self.main_window.show()

    def change(self, delta):
        self.count += delta
        self.label.text = str(self.count)

    def minus(self, widget):
        self.change(-1)

    def plus(self, widget):
        self.change(1)

    def reset(self, widget):
        self.count = 0
        self.label.text = "0"


def main():
    return CounterApp("Counter", "org.example.counter")


if __name__ == "__main__":
    main().main_loop()
