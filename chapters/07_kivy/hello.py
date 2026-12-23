"""Hello World на Kivy: одна метка и одна кнопка."""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label


class HelloApp(App):
    def build(self):
        self.title = "Hello Kivy"
        root = BoxLayout(orientation="vertical", padding=20, spacing=10)
        self.label = Label(text="Привет, Kivy!", font_size=32)
        button = Button(text="Нажми меня", size_hint_y=None, height=60, font_size=22)
        button.bind(on_press=self.on_click)
        root.add_widget(self.label)
        root.add_widget(button)
        return root

    def on_click(self, button):
        self.label.text = "Кнопка нажата"


if __name__ == "__main__":
    HelloApp().run()
