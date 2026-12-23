def bmi(weight_kg: float, height_cm: float) -> float:
    """Индекс массы тела: вес (кг) делится на квадрат роста (м)."""
    if weight_kg <= 0 or height_cm <= 0:
        raise ValueError("Вес и рост должны быть больше нуля")
    height_m = height_cm / 100
    return weight_kg / (height_m ** 2)


def category(value: float) -> str:
    """Категория по классификации ВОЗ для взрослых."""
    if value < 18.5:
        return "недостаточный вес"
    if value < 25:
        return "норма"
    if value < 30:
        return "избыточный вес"
    return "ожирение"
