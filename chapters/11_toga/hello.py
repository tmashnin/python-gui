"""Hello World на Toga: надпись и кнопка со счётчиком нажатий."""
import toga
from toga.style import Pack
from toga.style.pack import CENTER, COLUMN


class HelloApp(toga.App):
    def startup(self):
        self.count = 0
        self.label = toga.Label("Привет, Toga!", style=Pack(margin=20, font_size=24, text_align=CENTER))
        button = toga.Button("Нажми меня", on_press=self.on_press, style=Pack(margin=10))
        root = toga.Box(style=Pack(direction=COLUMN, margin=10))
        root.add(self.label)
        root.add(button)
        self.main_window = toga.MainWindow(title="Hello Toga", size=(400, 200))
        self.main_window.content = root
        self.main_window.show()

    def on_press(self, widget):
        self.count += 1
        self.label.text = f"Нажатий: {self.count}"


def main():
    return HelloApp("Hello", "org.example.hello")


if __name__ == "__main__":
    main().main_loop()
