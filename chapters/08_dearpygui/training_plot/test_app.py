import sys
sys.path.insert(0, ".")
import math
from plotmath import make_points

xs, ys = make_points("Синус", 1, 1)
assert len(xs) == 400 and xs[0] == -10 and abs(xs[-1] - 10) < 1e-9
assert abs(ys[0] - math.sin(-10)) < 1e-9
xs, ys = make_points("Парабола", 1, 0, -2, 2, 5)
assert xs == [-2, -1, 0, 1, 2] and ys == [4, 1, 0, 1, 4]
try:
    make_points("Нет такой", 1, 1)
    raise SystemExit("нет ошибки для неизвестной функции")
except KeyError:
    pass
print("plotmath OK")

import dearpygui.dearpygui as dpg
import app as plot_app
dpg.create_context()
state = {}
plot_app.build_ui(state)
dpg.set_value(state["a"], 2.0)
dpg.set_value(state["b"], 1.0)
plot_app.update(state)
series_x, series_y = dpg.get_value(state["series"])
assert len(series_y) == 400
assert abs(max(series_y) - 2.0) < 0.01, max(series_y)
assert dpg.get_value(state["formula"]) == "Формула: y = a·sin(b·x)"

dpg.set_value(state["combo"], "Парабола")
plot_app.on_change(None, None, state)
assert dpg.get_value(state["formula"]) == "Формула: y = a·x² + b"
dpg.destroy_context()
print("plot gui OK")
