import math

# Название функции -> (формула для подписи, функция от x, a и b)
FUNCTIONS = {
    "Синус": ("a·sin(b·x)", lambda x, a, b: a * math.sin(b * x)),
    "Косинус": ("a·cos(b·x)", lambda x, a, b: a * math.cos(b * x)),
    "Парабола": ("a·x² + b", lambda x, a, b: a * x * x + b),
}


def make_points(name: str, a: float, b: float, x_min: float = -10.0, x_max: float = 10.0, n: int = 400):
    """Возвращает два списка: координаты x и y для графика."""
    if name not in FUNCTIONS:
        raise KeyError(f"Неизвестная функция: {name}")
    if n < 2 or x_min >= x_max:
        raise ValueError("Нужно минимум две точки и x_min < x_max")
    func = FUNCTIONS[name][1]
    step = (x_max - x_min) / (n - 1)
    xs = [x_min + i * step for i in range(n)]
    ys = [func(x, a, b) for x in xs]
    return xs, ys


def formula(name: str) -> str:
    return FUNCTIONS[name][0]
