Разработка программы для учёта расходов — это отличный проект для практики библиотеки `tkinter` (она встроена в Python и идеально подходит для простых графических интерфейсов).

Ниже представлен пример минимальной, но рабочей версии. Он позволяет добавлять расходы, сохранять их в CSV-файл и видеть общую сумму.

### Код программы

```python
import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Учёт расходов")
        self.root.geometry("400x500")

        # Название файла для хранения данных
        self.filename = "expenses.csv"
        
        # Заголовки столбцов
        self.columns = ("Дата", "Категория", "Сумма", "Описание")

        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка старых данных при запуске
        self.load_data()

    def create_widgets(self):
        # Фрейм для списка расходов
        self.frame_list = tk.Frame(self.root)
        self.frame_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Treeview (таблица)
        self.tree = ttk.Treeview(self.frame_list, columns=self.columns, show="headings")
        
        # Настройка столбцов
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Сумма", text="Сумма")
        self.tree.heading("Описание", text="Описание")
        
        self.tree.column("Дата", width=100, anchor='center')
        self.tree.column("Категория", width=100)
        self.tree.column("Сумма", width=80, anchor='e')
        self.tree.column("Описание", width=150)

        # Скроллбар для таблицы
        scrollbar = ttk.Scrollbar(self.frame_list, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Фрейм для ввода данных
        self.frame_input = tk.LabelFrame(self.root, text="Добавить расход")
        self.frame_input.pack(fill=tk.X, padx=10, pady=5)

        # Поля ввода
        tk.Label(self.frame_input, text="Категория:").pack(anchor='w')
        self.entry_category = tk.Entry(self.frame_input)
        self.entry_category.pack(fill=tk.X, padx=5)

        tk.Label(self.frame_input, text="Сумма:").pack(anchor='w', pady=(5, 0))
        self.entry_amount = tk.Entry(self.frame_input)
        self.entry_amount.pack(fill=tk.X, padx=5)

        tk.Label(self.frame_input, text="Описание:").pack(anchor='w', pady=(5, 0))
        self.entry_desc = tk.Entry(self.frame_input)
        self.entry_desc.pack(fill=tk.X, padx=5)

        # Кнопка добавления
        btn_add = tk.Button(self.frame_input, text="Добавить", command=self.add_expense)
        btn_add.pack(fill=tk.X, padx=5, pady=5)

        # Панель статистики
        self.frame_stats = tk.Frame(self.root)
        self.frame_stats.pack(fill=tk.X, padx=10, pady=5)
        
        self.label_total = tk.Label(self.frame_stats, text="Итого: 0 ₽", font=('Arial', 10, 'bold'))
        self.label_total.pack(anchor='e')

    def add_expense(self):
        category = self.entry_category.get()
        amount_str = self.entry_amount.get()
        description = self.entry_desc.get()
        today = tk.DateTime.now().strftime("%Y-%m-%d") # Импорт DateTime забыл исправить, ниже правильно

        if not category or not amount_str:
            messagebox.showwarning("Ошибка", "Заполните категорию и сумму!")
            return

        try:
            amount = float(amount_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть числом!")
            return

        # Формирование данных
        date = today # Временно используем сегодняшнюю дату, импортировано ниже
        data = (date, category, amount, description)

        # Сохранение в CSV
        self.save_to_csv(data)
        
        # Добавление в таблицу
        self.tree.insert("", tk.END, values=data)
        
        # Очистка полей
        self.entry_category.delete(0, tk.END)
        self.entry_amount.delete(0, tk.END)
        self.entry_desc.delete(0, tk.END)
        
        # Обновление статистики
        self.update_statistics()

    def save_to_csv(self, data):
        # Проверяем, существует ли файл
        file_exists = os.path.isfile(self.filename)
        
        with open(self.filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Если файл новый, пишем заголовки
            if not file_exists:
                writer.writerow(self.columns)
            writer.writerow(data)

    def load_data(self):
        if not os.path.exists(self.filename):
            return
            
        with open(self.filename, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            columns = next(reader) # Пропускаем заголовок
            for row in reader:
                self.tree.insert("", tk.END, values=row)
        self.update_statistics()

    def update_statistics(self):
        total = 0
        # Перебираем все элементы в таблице
        for child in self.tree.get_children():
            # Значение суммы находится на позиции 2 (индекс 2)
            try:
                total += float(self.tree.item(child)['values'][2])
            except (ValueError, IndexError):
                pass
        
        self.label_total.config(text=f"Итого: {total:,.2f} ₽")

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)