class ShoppingList:
    """Список покупок без интерфейса: элементы хранятся как словари."""

    def __init__(self):
        self.items = []  # каждый элемент: {"name": str, "done": bool}

    def add(self, name: str) -> bool:
        name = name.strip()
        if not name or any(item["name"].lower() == name.lower() for item in self.items):
            return False  # пустое имя или дубликат не добавляем
        self.items.append({"name": name, "done": False})
        return True

    def remove(self, index: int) -> None:
        del self.items[index]

    def toggle(self, index: int) -> None:
        self.items[index]["done"] = not self.items[index]["done"]

    def left(self) -> int:
        """Сколько покупок ещё не отмечено."""
        return sum(1 for item in self.items if not item["done"])
