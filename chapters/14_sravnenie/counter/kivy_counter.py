from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button


class CounterLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=10, **kwargs)
        self.count = 0
        self.label = Label(text="0", font_size=40)
        self.add_widget(self.label)

        buttons = BoxLayout(size_hint_y=None, height=50, spacing=10)
        buttons.add_widget(Button(text="-1", on_press=lambda *_: self.change(-1)))
        buttons.add_widget(Button(text="Сброс", on_press=lambda *_: self.reset()))
        buttons.add_widget(Button(text="+1", on_press=lambda *_: self.change(1)))
        self.add_widget(buttons)

    def change(self, delta):
        self.count += delta
        self.label.text = str(self.count)

    def reset(self):
        self.count = 0
        self.label.text = "0"


class CounterApp(App):
    title = "Счётчик"

    def build(self):
        return CounterLayout()


if __name__ == "__main__":
    CounterApp().run()
