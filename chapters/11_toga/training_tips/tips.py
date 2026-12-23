import math
from dataclasses import dataclass


@dataclass
class Split:
    tip: float
    total: float
    per_person: float


def split_bill(bill: float, tip_percent: float, people: int, round_up: bool = False) -> Split:
    """Считает чаевые, итог и сумму на одного человека."""
    if bill < 0:
        raise ValueError("Сумма счёта не может быть отрицательной")
    if not 0 <= tip_percent <= 100:
        raise ValueError("Процент чаевых от 0 до 100")
    if people < 1:
        raise ValueError("Людей должно быть не меньше одного")
    tip = bill * tip_percent / 100
    total = bill + tip
    per_person = total / people
    if round_up:
        per_person = math.ceil(per_person)  # округляем вверх до целых рублей
    return Split(round(tip, 2), round(total, 2), round(per_person, 2))
