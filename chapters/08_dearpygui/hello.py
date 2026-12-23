"""Hello World на Dear PyGui: надпись, кнопка и шрифт с кириллицей."""
from pathlib import Path

import dearpygui.dearpygui as dpg

FONT_CANDIDATES = (
    "C:/Windows/Fonts/arial.ttf",                       # Windows
    "/System/Library/Fonts/Supplemental/Arial.ttf",     # macOS
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux
)


def on_click(sender, app_data, user_data):
    dpg.set_value(user_data, "Кнопка нажата")


dpg.create_context()

for path in FONT_CANDIDATES:
    if Path(path).exists():
        with dpg.font_registry():
            font = dpg.add_font(path, 22)
        dpg.bind_font(font)
        break

with dpg.window(tag="main", width=380, height=160):
    label = dpg.add_text("Привет, Dear PyGui!")
    dpg.add_button(label="Нажми меня", callback=on_click, user_data=label)

dpg.create_viewport(title="Hello Dear PyGui", width=400, height=200)
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.set_primary_window("main", True)
dpg.start_dearpygui()
dpg.destroy_context()
