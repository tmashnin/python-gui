"""Трекер расходов: интерфейс на Kivy. Логика — в shared/expenses.py."""
import sys
from datetime import date
from pathlib import Path

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"
TOUCH_HEIGHT = 56  # высота элементов для пальца, в пикселях


class ListScreen(Screen):
    """Экран со списком: итог, суммы по категориям и строки с кнопкой удаления."""

    def __init__(self, on_delete, **kwargs):
        super().__init__(name="list", **kwargs)
        self.on_delete = on_delete

        root = BoxLayout(orientation="vertical", padding=12, spacing=8)
        self.total_label = Label(text="", size_hint_y=None, height=40, font_size=20)
        self.totals_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=2)
        self.totals_box.bind(minimum_height=self.totals_box.setter("height"))

        self.rows = BoxLayout(orientation="vertical", size_hint_y=None, spacing=6)
        self.rows.bind(minimum_height=self.rows.setter("height"))
        scroll = ScrollView()
        scroll.add_widget(self.rows)

        self.add_button = Button(text="Добавить расход", size_hint_y=None,
                                 height=TOUCH_HEIGHT, font_size=20)
        for widget in (self.total_label, self.totals_box, scroll, self.add_button):
            root.add_widget(widget)
        self.add_widget(root)

    def render(self, ledger: Ledger):
        self.total_label.text = f"Итого: {ledger.total()}"

        self.totals_box.clear_widgets()
        for category, total in ledger.total_by_category().items():
            self.totals_box.add_widget(Label(text=f"{category}: {total}", font_size=16,
                                             size_hint_y=None, height=28))

        self.rows.clear_widgets()
        for index, e in enumerate(ledger.items):
            row = BoxLayout(size_hint_y=None, height=TOUCH_HEIGHT, spacing=6)
            row.add_widget(Label(text=f"{e.day.isoformat()}  {e.amount}  {e.category}  {e.note}"))
            # Лямбда по умолчанию фиксирует номер строки (см. раздел 7.5)
            delete = Button(text="×", size_hint_x=None, width=TOUCH_HEIGHT,
                            on_press=lambda button, index=index: self.on_delete(index))
            row.add_widget(delete)
            self.rows.add_widget(row)


class AddScreen(Screen):
    """Экран формы: дата, сумма, категория и заметка. Ошибки показываются во всплывающем окне."""

    def __init__(self, on_save, **kwargs):
        super().__init__(name="add", **kwargs)
        self.on_save = on_save
        self.last_error = ""

        root = BoxLayout(orientation="vertical", padding=12, spacing=10)
        self.date_input = TextInput(text=date.today().isoformat(), multiline=False,
                                    size_hint_y=None, height=TOUCH_HEIGHT, font_size=20)
        self.amount_input = TextInput(hint_text="Сумма, например 1250,50", multiline=False,
                                      size_hint_y=None, height=TOUCH_HEIGHT, font_size=20)
        self.category_spinner = Spinner(text=CATEGORIES[0], values=CATEGORIES,
                                        size_hint_y=None, height=TOUCH_HEIGHT, font_size=20)
        self.note_input = TextInput(hint_text="Заметка", multiline=False,
                                    size_hint_y=None, height=TOUCH_HEIGHT, font_size=20)
        self.save_button = Button(text="Сохранить", size_hint_y=None, height=TOUCH_HEIGHT,
                                  font_size=20, on_press=self.save)
        self.back_button = Button(text="Назад", size_hint_y=None, height=TOUCH_HEIGHT,
                                  font_size=20)

        for label, widget in (("Дата", self.date_input), ("Сумма", self.amount_input),
                              ("Категория", self.category_spinner), ("Заметка", self.note_input)):
            root.add_widget(Label(text=label, size_hint_y=None, height=24))
            root.add_widget(widget)
        root.add_widget(self.save_button)
        root.add_widget(self.back_button)
        self.add_widget(root)

    def reset(self):
        self.date_input.text = date.today().isoformat()
        self.amount_input.text = ""
        self.note_input.text = ""
        self.category_spinner.text = CATEGORIES[0]

    def save(self, button):
        try:
            self.on_save(self.date_input.text, self.amount_input.text,
                         self.category_spinner.text, self.note_input.text)
        except ExpenseError as err:
            self.last_error = str(err)
            Popup(title="Проверьте ввод", content=Label(text=self.last_error),
                  size_hint=(0.8, 0.3)).open()


class TrackerApp(App):
    title = "Трекер расходов"

    def __init__(self, ledger: Ledger | None = None, data_file: Path = DATA_FILE, **kwargs):
        super().__init__(**kwargs)
        self.ledger = ledger if ledger is not None else Ledger()
        self.data_file = data_file

    def build(self):
        self.sm = ScreenManager()
        self.list_screen = ListScreen(on_delete=self.delete_expense)
        self.add_screen = AddScreen(on_save=self.add_expense)
        self.sm.add_widget(self.list_screen)
        self.sm.add_widget(self.add_screen)

        self.list_screen.add_button.bind(on_press=lambda button: self.show("add"))
        self.add_screen.back_button.bind(on_press=lambda button: self.show("list"))
        self.refresh()
        return self.sm

    def show(self, name: str):
        if name == "add":
            self.add_screen.reset()
        self.sm.current = name

    def add_expense(self, day_text: str, amount_text: str, category: str, note: str):
        day = parse_date(day_text)
        amount = parse_amount(amount_text)
        self.ledger.add(day, amount, category, note)
        self.refresh()
        self.show("list")

    def delete_expense(self, index: int):
        self.ledger.remove(index)
        self.refresh()

    def refresh(self):
        self.list_screen.render(self.ledger)

    def on_stop(self):
        # Kivy вызывает on_stop при закрытии окна: здесь сохраняем данные
        self.ledger.save(self.data_file)


def load_ledger(path: Path) -> Ledger:
    return Ledger.open(path)


if __name__ == "__main__":
    TrackerApp(load_ledger(DATA_FILE), DATA_FILE).run()
