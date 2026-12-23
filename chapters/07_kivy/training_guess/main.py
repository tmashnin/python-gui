from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from game import GuessGame


class GuessLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=20, spacing=12, **kwargs)
        self.game = GuessGame(1, 100)

        self.title = Label(text="Я загадал число от 1 до 100", font_size=22)
        self.hint = Label(text="Попробуйте угадать", font_size=20)
        self.counter = Label(text="Попыток: 0", font_size=16)

        # multiline=False: поле одной строки; on_text_validate срабатывает на Enter
        self.entry = TextInput(hint_text="Ваше число", multiline=False, input_filter="int",
                               size_hint_y=None, height=56, font_size=22)
        self.entry.bind(on_text_validate=self.submit)

        self.check_button = Button(text="Проверить", size_hint_y=None, height=56, font_size=20)
        self.check_button.bind(on_press=self.submit)

        self.new_button = Button(text="Новая игра", size_hint_y=None, height=48)
        self.new_button.bind(on_press=self.restart)

        for widget in (self.title, self.hint, self.counter, self.entry, self.check_button, self.new_button):
            self.add_widget(widget)

    def submit(self, *args):
        text = self.entry.text.strip()
        self.entry.text = ""
        if not text:
            self.hint.text = "Введите число"
            return
        self.hint.text = self.game.guess(int(text))
        self.counter.text = f"Попыток: {self.game.attempts}"

    def restart(self, *args):
        self.game.new_game()
        self.hint.text = "Попробуйте угадать"
        self.counter.text = "Попыток: 0"
        self.entry.text = ""


class GuessApp(App):
    title = "Угадай число"

    def build(self):
        return GuessLayout()


if __name__ == "__main__":
    GuessApp().run()
