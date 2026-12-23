"""Hello World на Flet: заголовок, кнопка и счётчик нажатий."""
import flet as ft


def main(page: ft.Page):
    page.title = "Hello Flet"
    page.window.width = 400
    page.window.height = 220

    count = {"value": 0}
    label = ft.Text("Привет, Flet!", size=32)
    counter = ft.Text("Нажатий: 0", size=18)

    def on_click(e):
        count["value"] += 1
        counter.value = f"Нажатий: {count['value']}"
        page.update()

    page.add(label, counter, ft.FilledButton("Нажми меня", on_click=on_click))


if __name__ == "__main__":
    ft.run(main)
