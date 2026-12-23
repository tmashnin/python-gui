"""Логика блокнота: текст, путь к файлу и признак несохранённых изменений. Без окна."""
from pathlib import Path


class Document:
    def __init__(self, text: str = "", path: Path | None = None):
        self.text = text
        self.path = path
        self.saved_text = text  # текст на момент последнего сохранения или открытия

    @property
    def dirty(self) -> bool:
        return self.text != self.saved_text

    def title(self) -> str:
        name = self.path.name if self.path else "Без имени"
        return f"{name}{' *' if self.dirty else ''} — Блокнот"

    def save(self, path: Path | None = None):
        if path is not None:
            self.path = Path(path)
        if self.path is None:
            raise ValueError("Нет пути для сохранения")
        self.path.write_text(self.text, encoding="utf-8")
        self.saved_text = self.text

    @classmethod
    def open(cls, path: Path) -> "Document":
        path = Path(path)
        return cls(path.read_text(encoding="utf-8"), path)
