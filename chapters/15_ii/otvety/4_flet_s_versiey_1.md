Вот готовое приложение на Flet 1.1.4, собранное в один файл `app.py`.

### Основные изменения для версии 1.x:
1.  **`page.add()`**: Вместо добавления элементов по одному теперь используется пакетный добавление списками или вызовом `page.add(*controls)`.
2.  **`page.update()`**: Всегда вызывается в конце обработки событий, чтобы обновить интерфейс.
3.  **`ft.Control`**: Базовый класс, от которого наследуются все виджеты.
4.  **`ft.ListView`**: Для списков записей используется этот виджет с параметром `auto_scroll=True` для автоматического скролла вниз.

### Код приложения (`app.py`):

```python
import flet as ft

def main(page: ft.Page):
    # Настройка страницы
    page.title = "Личный счет"
    page.theme_mode = ft.ThemeMode.LIGHT  # Светлая тема по умолчанию
    page.theme = ft.Theme(color_scheme_seed="teal")
    page.window.width = 400
    page.window.height = 600

    # --- Данные ---
    # Храним записи как словари: {"amount": ..., "category": ...}
    expenses = []
    
    # Список категорий для выпадающего списка
    categories = ["Еда", "Транспорт", "Работа", "Здоровье", "Дом", "Другое"]

    # --- Виджеты ---
    
    # Поле ввода суммы
    amount_field = ft.TextField(label="Сумма", width=200, keyboard_type=ft.KeyboardType.NUMBER)

    # Выпадающий список категорий
    category_dropdown = ft.Dropdown(
        label="Категория",
        options=[ft.dropdown.Option(c) for c in categories],
        width=200
    )

    # Кнопка добавления
    add_btn = ft.ElevatedButton(text="Добавить", on_click=lambda e: add_expense())

    # Список записей (используем ListView для эффективной работы)
    # auto_scroll=True будет прокручивать список вниз при добавлении новой записи
    expense_list_view = ft.ListView(
        expand=True, 
        spacing=10, 
        padding=10,
        auto_scroll=True
    )

    # Поле итогов (итоговая сумма)
    total_text = ft.Text(value="Итого: 0 ₽", size=20, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.RIGHT)

    # Переключатель тёмной темы
    theme_switch = ft.Switch(
        label="Тёмная тема", 
        value=False, 
        on_click=lambda e: toggle_theme(e)
    )

    # --- Функции ---

    def add_expense():
        """Добавляет новую запись в список"""
        amount_str = amount_field.value
        category = category_dropdown.value

        # Простая валидация
        if not amount_str:
            # Можно показать SnackBar, но для простоты просто вернёмся
            return

        try:
            amount = float(amount_str)
        except ValueError:
            amount = 0.0

        # Создаем контейнер для одной записи
        record_card = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(f"{amount:.2f} ₽", width=100, style=ft.TextStyle(color=ft.colors.BLACK87)),
                    ft.Text(category if category else "—", width=150, style=ft.TextStyle(color=ft.colors.GREY)),
                    ft.Icon(ft.icons.DELETE, color=ft.colors.RED_300, size=20) # иконка удаления для примера
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            ),
            border=ft.border.all(1, ft.colors.OUTLINE),
            border_radius=5,
            padding=10
        )

        # Добавляем запись в список виджетов
        expense_list_view.controls.append(record_card)
        
        # Очищаем поле ввода
        amount_field.value = ""
        # Обновляем итог
        update_total()
        
        # Обновляем страницу
        page.update()

    def update_total():
        """Вычисляет и обновляет итоговую сумму"""
        total = 0.0
        # Проходим по всем控制项 в списке
        for ctrl in expense_list_view.controls:
            # Пытаемся найти текст с суммой (первый элемент ряда)
            # Это упрощенная логика, в реальном проекте лучше хранить данные отдельно
            if ctrl.content and ctrl.content.controls:
                try:
                    # Текст может быть "150.50 ₽"
                    val = float(ctrl.content.controls[0].value.split(" ")[0])
                    total += val
                except (ValueError, IndexError):
                    pass
        
        total_text.value = f"Итого: {total:.2f} ₽"
        page.update()

    def toggle_theme(e):
    """Переключает тему страницы"""
        # page.theme_mode - это свойство page
        if e.control.value:
            page.theme_mode = ft.ThemeMode.DARK
        else:
            page.theme_mode = ft.ThemeMode.LIGHT
        page.update()

    # --- Размещение элементов на странице ---
    
    # Используем ft.Column для вертикальной компоновки
    page.add(
        ft.Column(
            controls=[
                # Строка с полями ввода и кнопкой
                ft.Row(
                    controls=[
                        amount_field,
                        category_dropdown,
                        add_btn
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER
                ),
                # Разделитель или пустое место
                ft.Divider(height=20, thickness=0),
                
                # Список расходов
                ft.Text("История расходов", size=16, weight=ft.FontWeight.BOLD),
                expense_list_view,
                
                # Итог и переключатель темы внизу
                ft.Row(
                    controls=[
                        total_text,
                        ft.Spacer(), # Пushing elements to edges
                        theme_switch
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                )
            ],
            expand=True
        )
    )

# Запуск приложения
if __name__ == "__main__":
    ft.app(target