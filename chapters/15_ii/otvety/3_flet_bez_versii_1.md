Вот готовое приложение Flet, записанное в одном файле `app.py`. Оно сохраняет данные в локальном файле `expenses.json`, чтобы список сохранялся после перезапуска.

### Код приложения (`app.py`)

```python
import flet as ft
import json
import os

# Путь для сохранения данных
DATA_FILE = "expenses.json"

def load_data():
    """Загружает данные из файла"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_data(data):
    """Сохраняет данные в файл"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def main(page: ft.Page):
    page.title = "Мой бюджет"
    page.theme_mode = ft.ThemeMode.LIGHT # Начальный режим
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.padding = 20

    # Список категорий (можно расширять)
    categories = ["Еда", "Транспорт", "Развлечения", "Косметика", "Другое"]

    # Список записей
    records = load_data()
    records_list = ft.Column(spacing=10)

    # Поле суммы
    amount_field = ft.TextField(label="Сумма", keyboard_type="number", width=300)

    # Выпадающий список категорий
    category_dropdown = ft.Dropdown(
        label="Категория",
        options=[ft.dropdown.Option(c) for c in categories],
        width=300
    )

    # Итоговая сумма
    total_text = ft.Text(f"Итого: 0 руб.", size=20, weight=ft.FontWeight.BOLD)

    # Функция добавления записи
    def add_record(e):
        text = amount_field.value.strip()
        if not text:
            return
        
        try:
            value = float(text)
        except ValueError:
            # Можно добавить SnackBar для ошибки, но для простоты показываем текст
            amount_field.error_text = "Введите число!"
            page.update()
            return

        # Добавляем запись в список
        records_list.controls.append(
            ft.Row(
                controls=[
                    ft.Text(f"{value} руб.", width=200),
                    ft.Text(category_dropdown.value, width=150),
                ],
                alignment=ft.MainAxisAlignment.START
            )
        )
        
        # Сохраняем и обновляем итог
        records.append({"amount": value, "category": category_dropdown.value})
        save_data(records)
        
        # Пересчет итога
        total = sum(r["amount"] for r in records)
        total_text.value = f"Итого: {total:.2f} руб."
        
        # Очищаем поля
        amount_field.value = ""
        category_dropdown.value = categories[0] # Сбрасываем до первой
        amount_field.error_text = None
        
        page.update()

    # Кнопка добавить
    add_btn = ft.ElevatedButton("Добавить", on_click=add_record, width=300)

    # Переключатель темы
    def toggle_theme(e):
        page.theme_mode = ft.ThemeMode.DARK if page.theme_mode == ft.ThemeMode.LIGHT else ft.ThemeMode.LIGHT
        # Обновляем текст итога, чтобы цвета подхватились корректно (опционально)
        page.update()

    theme_switch = ft.Switch(
        label="Тёмная тема",
        value=False,
        on_change=toggle_theme
    )

    # Собираем интерфейс
    page.add(
        ft.Column(
            controls=[
                ft.Text("Мои расходы", size=30, weight=ft.FontWeight.BOLD),
                ft.Row(
                    controls=[amount_field, category_dropdown],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10
                ),
                add_btn,
                ft.Divider(),
                ft.Text("История:", size=16, weight=ft.FontWeight.W_500),
                records_list,
                ft.Divider(),
                ft.Row(
                    controls=[total_text, theme_switch],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                )
            ],
            spacing=15
        )
    )

    # Заполняем список при старте
    for r in records:
        records_list.controls.append(
            ft.Row(
                controls=[
                    ft.Text(f"{r['amount']} руб.", width=200),
                    ft.Text(r['category'], width=150),
                ]
            )
        )
    
    # Финальный расчет при запуске
    total = sum(r["amount"] for r in records)
    total_text.value = f"Итого: {total:.2f} руб."
    page.update()

ft.app(target=main)
```

### Как это работает:

1.  **Интерфейс**: При запуске вы видите поле для ввода суммы, dropdown с категориями и кнопку "Добавить".
2.  **Добавление**: Вводите сумму, выбираете категорию и нажимаете кнопку. Запись появляется в списке ниже.
3.  **Сохранение**: Данные автоматически сохраняются в файл `expenses.json` в той же папке, где лежит скрипт. При следующем запуске приложения ваши записи останутся на месте.
4.  **Итог**: Внизу всегда показывается сумма всех добавленных записей.
5.  **Тема**: Переключатель в правом верхнем углу (или в строке с итогом) переключает светлую и темную тему Flet.

Просто создайте файл `app.py`, скопируйте туда этот код и запустите его командой `python app.py`.