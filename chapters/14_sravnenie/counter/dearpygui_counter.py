from pathlib import Path

import dearpygui.dearpygui as dpg

# Во встроенном шрифте нет кириллицы: без этих строк вместо «Сброс» видны знаки вопроса
FONTS = ("C:/Windows/Fonts/arial.ttf",
         "/System/Library/Fonts/Supplemental/Arial.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")

count = 0


def change(delta):
    global count
    count += delta
    dpg.set_value("counter_text", str(count))


def reset():
    global count
    count = 0
    dpg.set_value("counter_text", "0")


dpg.create_context()
font_path = next((p for p in FONTS if Path(p).exists()), None)
if font_path:
    with dpg.font_registry():
        font = dpg.add_font(font_path, 18)
    dpg.bind_font(font)

with dpg.window(tag="main", label="Счётчик", width=260, height=150, no_resize=True):
    dpg.add_text("0", tag="counter_text")
    with dpg.group(horizontal=True):
        dpg.add_button(label="-1", width=70, callback=lambda: change(-1))
        dpg.add_button(label="Сброс", width=70, callback=reset)
        dpg.add_button(label="+1", width=70, callback=lambda: change(1))

dpg.create_viewport(title="Счётчик", width=280, height=170)
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.set_primary_window("main", True)
dpg.start_dearpygui()
dpg.destroy_context()
