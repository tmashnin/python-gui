import FreeSimpleGUI as sg


def apply(event, count):
    if event == "-1":
        return count - 1
    if event == "+1":
        return count + 1
    if event == "Сброс":
        return 0
    return count


def make_window():
    layout = [
        [sg.Text("0", key="-COUNT-", font=("Arial", 24), justification="center", expand_x=True)],
        [sg.Button("-1", size=(6, 1)), sg.Button("Сброс", size=(6, 1)), sg.Button("+1", size=(6, 1))],
    ]
    return sg.Window("Счётчик", layout, size=(260, 150), finalize=True)


if __name__ == "__main__":
    window = make_window()
    count = 0
    while True:
        event, _ = window.read()
        if event == sg.WIN_CLOSED:
            break
        count = apply(event, count)
        window["-COUNT-"].update(str(count))
    window.close()
