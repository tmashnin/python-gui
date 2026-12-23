import math
import secrets
import string

LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*-_=+?"


def build_pool(upper: bool, digits: bool, symbols: bool) -> str:
    pool = LOWER
    if upper:
        pool += UPPER
    if digits:
        pool += DIGITS
    if symbols:
        pool += SYMBOLS
    return pool


def generate(length: int, upper: bool = True, digits: bool = True, symbols: bool = False) -> str:
    """Генерирует пароль. secrets — генератор для секретов, в отличие от random."""
    if length < 4:
        raise ValueError("Пароль должен быть не короче 4 символов")
    # Каждый выбранный набор символов попадает в пароль хотя бы один раз
    required = [secrets.choice(LOWER)]
    if upper:
        required.append(secrets.choice(UPPER))
    if digits:
        required.append(secrets.choice(DIGITS))
    if symbols:
        required.append(secrets.choice(SYMBOLS))
    if len(required) > length:
        raise ValueError("Слишком короткий пароль для выбранных наборов символов")
    pool = build_pool(upper, digits, symbols)
    rest = [secrets.choice(pool) for _ in range(length - len(required))]
    chars = required + rest
    # Перемешиваем, чтобы обязательные символы не стояли в начале
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def entropy_bits(length: int, upper: bool, digits: bool, symbols: bool) -> float:
    """Оценка стойкости: сколько бит занимает случайный выбор из алфавита."""
    return length * math.log2(len(build_pool(upper, digits, symbols)))


def strength(bits: float) -> str:
    if bits < 40:
        return "слабый"
    if bits < 70:
        return "средний"
    return "надёжный"
