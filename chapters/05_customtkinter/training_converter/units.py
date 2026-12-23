# Все единицы выражены в метрах: так переводить между ними проще всего.
TO_METERS = {
    "мм": 0.001,
    "см": 0.01,
    "м": 1.0,
    "км": 1000.0,
    "дюйм": 0.0254,
    "фут": 0.3048,
    "миля": 1609.344,
}


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Переводит длину из одной единицы в другую через метры."""
    if from_unit not in TO_METERS or to_unit not in TO_METERS:
        raise KeyError(f"Неизвестная единица: {from_unit} или {to_unit}")
    meters = value * TO_METERS[from_unit]
    return meters / TO_METERS[to_unit]


def format_result(value: float) -> str:
    """Красивый вывод: без лишних нулей, но не больше 6 знаков."""
    if value == 0:
        return "0"
    if abs(value) >= 1e6 or abs(value) < 1e-4:
        return f"{value:.3e}"
    return f"{value:.6g}"
