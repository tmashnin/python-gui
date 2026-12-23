import dearpygui.dearpygui as dpg
from plotmath import FUNCTIONS, formula, make_points


def build_ui(state):
    """Создаёт элементы интерфейса и сохраняет их идентификаторы в state."""
    with dpg.window(tag="main", label="График функции", width=620, height=520):
        state["combo"] = dpg.add_combo(list(FUNCTIONS), default_value="Синус", label="Функция",
                                       width=200, callback=on_change, user_data=state)
        state["a"] = dpg.add_slider_float(label="a (амплитуда)", default_value=1.0,
                                          min_value=-5.0, max_value=5.0, width=300, callback=on_change, user_data=state)
        state["b"] = dpg.add_slider_float(label="b (частота)", default_value=1.0,
                                          min_value=0.1, max_value=3.0, width=300, callback=on_change, user_data=state)
        state["formula"] = dpg.add_text("")
        with dpg.plot(label="Точки графика", height=340, width=-1):
            dpg.add_plot_legend()
            state["x_axis"] = dpg.add_plot_axis(dpg.mvXAxis, label="x")
            state["y_axis"] = dpg.add_plot_axis(dpg.mvYAxis, label="y")
            state["series"] = dpg.add_line_series([], [], label="y(x)", parent=state["y_axis"])
        state["info"] = dpg.add_text("")
    dpg.set_primary_window("main", True)
    update(state)


def update(state):
    name = dpg.get_value(state["combo"])
    a = dpg.get_value(state["a"])
    b = dpg.get_value(state["b"])
    xs, ys = make_points(name, a, b)
    dpg.set_value(state["series"], [xs, ys])
    dpg.set_value(state["formula"], f"Формула: y = {formula(name)}")
    dpg.set_value(state["info"], f"Максимум на отрезке [-10; 10]: {max(ys):.2f}")
    dpg.fit_axis_data(state["x_axis"])
    dpg.fit_axis_data(state["y_axis"])


def on_change(sender, app_data, user_data):
    # user_data — словарь state, который передан в callback при создании элемента
    update(user_data)


if __name__ == "__main__":
    dpg.create_context()
    state = {}
    build_ui(state)
    dpg.create_viewport(title="График функции", width=640, height=560)
    dpg.setup_dearpygui()
    dpg.show_viewport()
    dpg.start_dearpygui()
    dpg.destroy_context()
