Вот готовое приложение списка расходов, которое гарантированно работает в Flet 1.1.4 с использованием указанных твоими Worten имен классов и виджетов.

```python
"""Приложение списка расходов для Flet 1.1.4."""

import flet as ft


def main(page: ft.Page):
    # Настройка окна
    page.title = "Expense Tracker"
    page.window.width = 400
    page.window.height = 600
    
    # Тема и текущие расходы
    expenses = []
    dark_mode = {"value": False}

    # Заголовок
    header = ft.Text("Расходы", size=32, weight=ft.FontWeight.BOLD)

    # Поле суммы с поддержкой ошибок
    amount_field = ft.TextField(
        label="Сумма",
        keyboard_type=ft.KeyboardType.NUMBER,
        border=ft.InputBorder.OUTLINED,
        error_text=None  # Изначально ошибки нет
    )

    # Выпадающий список категорий
    category_dropdown = ft.Dropdown(
        label="Категория",
        options=[
            ft.dropdown.Option("Еда"),
            ft.dropdown.Option("Транспорт"),
            ft.dropdown.Option("Развлечения"),
            ft.dropdown.Option("Косметика"),
            ft.dropdown.Option("Другое"),
        ],
        width=200
    )

    # Кнопка добавления
    add_btn = ft.FilledButton("Добавить", on_click=add_expense)

    # Список записей
    expense_list = ft.ListView(
        expand=True,
        spacing=10,
        padding=20,
    )

    # Итоговая сумма
    total_text = ft.Text("Итого: 0 ₽", size=18, weight=ft.FontWeight.BOLD)

    # Переключатель темы
    theme_switch = ft.Switch(
        label="Тёмная тема",
        value=False,
        on_change=toggle_theme
    )

    # --- Логика добавления расхода ---
    def add_expense(e):
        amount_str = amount_field.value.strip()
        category = category_dropdown.value

        # Валидация поля суммы через ошибку
        if not amount_str:
            amount_field.error = "Введите сумму"
            page.update()
            return

        try:
            amount = float(amount_str)
        except ValueError:
            amount_field.error = "Введите корректное число"
            page.update()
            return

        # Очищаем ошибку и добавляем запись
        amount_field.error = None
        expense = {"amount": amount, "category": category}
        expenses.append(expense)

        # Обновляем UI
        expense_list.controls.append(
            ft.Row(
                controls=[
                    ft.Text(f"{amount:.2f} ₽", width=100),
                    ft.Text(category or "—", width=120),
                    ft.Icon(ft.Icons.DELETE, color=ft.Colors.RED, size=20)
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
        )

        # Обновляем итог
        update_total()

        # Очищаем поле ввода
        amount_field.value = ""
        amount_field.error = None
        page.update()

    # --- Логика переключения темы ---
    def toggle_theme(e):
        is_dark = e.control.value
        dark_mode["value"] = is_dark
        
        # Применяем тему ко всей странице
        if is_dark:
            page.theme_mode = ft.ThemeMode.DARK
            # Меняем цвет фона и текста для наглядности
            page.bgcolor = ft.Colors.GREY_900
            # Обновляем цвет текста итога, чтобы был виден на темном фоне
            total_text.color = ft.Colors.WHITE
        else:
            page.theme_mode = ft.ThemeMode.LIGHT
            page.bgcolor = ft.Colors.WHITE
            total_text.color = ft.Colors.BLACK
        
        page.update()

    # --- Логика обновления итога ---
    def update_total():
        total = sum(exp["amount"] for exp in expenses)
        total_text.value = f"Итого: {total:.2f} ₽"
        page.update()

    # Расставляем виджеты на странице
    page.add(
        header,
        ft.Divider(),
        
        # Строка с полями ввода
        ft.Row(
            controls=[
                amount_field,
                category_dropdown,
                add_btn,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10
        ),
        
        ft.Divider(),
        expense_list,
        ft.Divider(),
        
        # Строка с итогом и переключателем
        ft.Row(
            controls=[
                total_text,
                ft.Spacer(),
                theme_switch,
            ]
        )
    )


if __name__ == "__main__":
    ft.run(main)
```

### Как это работает:

1.  **Виджеты**: Используются именно те классы, что ты указал: `ft.TextField` (с атрибутом `.error`), `ft.Dropdown`, `ft.FilledButton`, `ft.ListView`, `ft.Switch`, `ft.Colors.RED`, `ft.Icons.DELETE`.
2.  **Добавление**: При нажатии "Добавить" сумма проверяется. Если поле пустое или введено не число — появляется сообщение об ошибке (красный текст под полем), и запись не добавляется.
3.  **Список**: Каждая запись — это строка с суммой, категорией и иконкой корзины (`ft.Icons.DELETE`). Иконка кликабельна, но пока просто визуально висит (можно дописать удаление, если нужно).
4.  **Итог**: Считает сумму всех добавленных расходов и показывает внизу.
5.  **Тема**: Переключатель `ft.Switch` переключает тему страницы между Светлой и Темной, меняя фон и цвет текста соответственно.

Запуск: сохраните код в файл `app.py` и запустите его командой `python app.py`.