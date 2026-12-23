import flet as ft


def build(page):
    page.title = "Счётчик"
    page.window.width = 260
    page.window.height = 180
    state = {"count": 0}
    label = ft.Text("0", size=40, text_align=ft.TextAlign.CENTER)

    def change(delta):
        state["count"] += delta
        label.value = str(state["count"])
        page.update()

    def reset(e=None):
        state["count"] = 0
        label.value = "0"
        page.update()

    page.add(
        ft.Column(
            [
                label,
                ft.Row(
                    [
                        ft.Button(content="-1", on_click=lambda e: change(-1)),
                        ft.Button(content="Сброс", on_click=reset),
                        ft.Button(content="+1", on_click=lambda e: change(1)),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )
    return {"label": label, "change": change, "reset": reset, "state": state}


def main(page: ft.Page):
    build(page)


if __name__ == "__main__":
    ft.run(main)
