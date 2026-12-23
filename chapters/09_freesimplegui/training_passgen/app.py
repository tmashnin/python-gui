import FreeSimpleGUI as sg
from passgen import generate, entropy_bits, strength


def make_window():
    layout = [
        [sg.Text("Длина пароля:"), sg.Slider(range=(4, 32), default_value=12, orientation="h",
                                             key="-LENGTH-", size=(30, 15), enable_events=True)],
        [sg.Checkbox("Заглавные буквы", default=True, key="-UPPER-", enable_events=True)],
        [sg.Checkbox("Цифры", default=True, key="-DIGITS-", enable_events=True)],
        [sg.Checkbox("Символы (!@#...)", default=False, key="-SYMBOLS-", enable_events=True)],
        [sg.Input("", key="-PASSWORD-", size=(40, 1), readonly=True)],
        [sg.Text("", key="-STRENGTH-", size=(50, 1))],
        [sg.Push(), sg.Button("Сгенерировать", key="-GENERATE-", bind_return_key=True),
         sg.Button("Копировать", key="-COPY-"), sg.Button("Выход", key="-EXIT-")],
    ]
    return sg.Window("Генератор паролей", layout, finalize=True)


def current_settings(values):
    length = int(values["-LENGTH-"])
    return length, values["-UPPER-"], values["-DIGITS-"], values["-SYMBOLS-"]


def describe(window, values):
    """Показывает сгенерированный пароль и его оценку стойкости."""
    length, upper, digits, symbols = current_settings(values)
    password = generate(length, upper, digits, symbols)
    bits = entropy_bits(length, upper, digits, symbols)
    window["-PASSWORD-"].update(password)
    window["-STRENGTH-"].update(f"Стойкость: {strength(bits)} (≈ {bits:.0f} бит)")
    return password


if __name__ == "__main__":
    window = make_window()
    describe(window, window.read(timeout=0)[1])
    while True:
        event, values = window.read()
        if event in (sg.WIN_CLOSED, "-EXIT-"):
            break
        if event in ("-GENERATE-", "-LENGTH-", "-UPPER-", "-DIGITS-", "-SYMBOLS-"):
            describe(window, values)
        if event == "-COPY-" and values["-PASSWORD-"]:
            sg.clipboard_set(values["-PASSWORD-"])
            window["-STRENGTH-"].update("Пароль скопирован в буфер обмена")
    window.close()
