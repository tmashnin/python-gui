import flet as ft
from habits import DAYS, HabitTracker


def build(page: ft.Page):
    """Строит интерфейс и возвращает элементы и обработчики (удобно для тестов)."""
    page.title = "Трекер привычек"
    page.window.width = 520
    page.window.height = 640
    tracker = HabitTracker()

    name_field = ft.TextField(label="Новая привычка", hint_text="Например, зарядка", expand=True,
                              on_submit=lambda e: add_habit())
    habits_column = ft.Column(spacing=8)
    message = ft.Text("")

    def add_habit():
        if tracker.add(name_field.value):
            name_field.value = ""
            message.value = ""
            redraw()
        else:
            message.value = "Введите новое название"
        page.update()

    def toggle(name, day):
        def handler(e):
            tracker.toggle(name, day)
            redraw()
            page.update()
        return handler

    def remove(name):
        def handler(e):
            tracker.remove(name)
            redraw()
            page.update()
        return handler

    def redraw():
        habits_column.controls.clear()
        for name in tracker.habits:
            days_row = ft.Row(
                [ft.Checkbox(label=day, value=tracker.habits[name][i], on_change=toggle(name, i))
                 for i, day in enumerate(DAYS)],
                wrap=True, spacing=0,
            )
            bar = ft.ProgressBar(value=tracker.progress(name), width=400)
            habits_column.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Row([ft.Text(name, weight=ft.FontWeight.BOLD, expand=True),
                                ft.IconButton(icon=ft.Icons.DELETE, on_click=remove(name))]),
                        days_row,
                        bar,
                    ]),
                    padding=12, border_radius=8, bgcolor=ft.Colors.with_opacity(0.05, ft.Colors.BLACK),
                )
            )

    page.add(
        ft.Text("Трекер привычек", size=24, weight=ft.FontWeight.BOLD),
        ft.Row([name_field, ft.Button(content="Добавить", on_click=lambda e: add_habit())]),
        message,
        habits_column,
    )
    return {"tracker": tracker, "name_field": name_field, "habits_column": habits_column,
            "message": message, "add_habit": add_habit, "toggle": toggle, "remove": remove, "redraw": redraw}


def main(page: ft.Page):
    build(page)


if __name__ == "__main__":
    ft.run(main)
