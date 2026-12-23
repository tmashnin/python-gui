"""Hello World на FreeSimpleGUI: текст и кнопка в одном окне."""
import FreeSimpleGUI as sg

layout = [
    [sg.Text("Привет, FreeSimpleGUI!", font=("Arial", 24), key="-HELLO-")],
    [sg.Button("Нажми меня", key="-CLICK-"), sg.Button("Закрыть", key="-EXIT-")],
]

window = sg.Window("Hello FreeSimpleGUI", layout, size=(420, 160), finalize=True)

while True:
    event, values = window.read()
    if event in (sg.WIN_CLOSED, "-EXIT-"):
        break
    if event == "-CLICK-":
        window["-HELLO-"].update("Кнопка нажата")

window.close()
