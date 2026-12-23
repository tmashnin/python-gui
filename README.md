# Исходники книги «Настольные приложения на Python»

Книга Тимура Машнина, 2026. Здесь лежат все примеры и проекты из книги. Примеры проверены на Python 3.13 (Linux). Исключение — папка `chapters/15_ii/otvety`: там ответы модели как есть, вместе с ошибками, которые разбирает глава 15.

## Что в репозитории

- `shared/` — логика сквозного продукта, трекера расходов. Без интерфейса, используется во всех главах.
- `chapters/NN_<библиотека>/` — глава: интерфейс трекера на этой библиотеке (`app.py`), тесты (`test_gui.py`), тренировка главы (папка `training_*`), зависимости (`requirements.txt`).
- `run_tests.py` — запускает тесты всех глав.

Текст глав в репозиторий не входит: здесь только код, который читатель запускает. Сама книга издаётся отдельно.

## Главы

| Глава | Библиотека | Папка | Тренировка главы |
|---|---|---|---|
| 1 | Введение и сравнение | — (логика в `shared/`) | — |
| 2 | PySide6 | `chapters/02_pyside6` | `training_bmi/` — калькулятор ИМТ |
| 3 | PyQt6 | `chapters/03_pyqt6` | `training_shopping/` — список покупок |
| 4 | Tkinter | `chapters/04_tkinter` | `training_countdown/` — таймер |
| 5 | customtkinter | `chapters/05_customtkinter` | `training_converter/` — конвертер единиц |
| 6 | wxPython | `chapters/06_wxpython` | `training_notepad/` — блокнот |
| 7 | Kivy | `chapters/07_kivy` | `training_guess/` — «Угадай число» |
| 8 | Dear PyGui | `chapters/08_dearpygui` | `training_plot/` — график функции |
| 9 | FreeSimpleGUI | `chapters/09_freesimplegui` | `training_passgen/` — генератор паролей |
| 10 | Flet | `chapters/10_flet` | `training_habits/` — трекер привычек |
| 11 | Toga | `chapters/11_toga` | `training_tips/` — калькулятор чаевых |
| 12 | pywebview | `chapters/12_pywebview` | `training_multiply/` — таблица умножения |
| 13 | Сборка и распространение | `chapters/13_sborka` | — (проверка сборки `build_check.py`) |
| 14 | Сравнение библиотек | `chapters/14_sravnenie` | — (счётчик на 11 библиотеках и советчик) |
| 15 | Программа вместе с ИИ | `chapters/15_ii` | — (задания, ответы модели и приёмка) |

## Установка

Нужен Python 3.13. Зависимости у каждой главы свои: их ставят из `requirements.txt` этой главы.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r chapters/03_pyqt6/requirements.txt
```

Tkinter входит в Python. На Linux его может не быть: тогда установите пакет `python3-tk` (или аналог для вашего дистрибутива).

wxPython на Linux требует системную GTK 3 (в Debian и Ubuntu пакет `libgtk-3-0`). Без неё `import wx` падает с сообщением `libgtk-3.so.0: cannot open shared object file`. На Windows и macOS дополнительных библиотек не нужно.

## Запуск трекера

Каждую главу можно запустить отдельно:

```bash
cd chapters/03_pyqt6
python app.py
```

Трекер сохраняет данные в файл `expenses.json` в домашней папке. Файл общий для всех глав.

## Тесты

Все тесты разом:

```bash
python run_tests.py
```

Скрипт запускает тесты каждой главы в её папке и печатает итог. Перед этим установите зависимости нужных глав.

Для тестов интерфейса нужен экран:

- **Windows и macOS:** экран есть, ничего дополнительно делать не нужно.
- **Linux без рабочего стола:** запустите виртуальный экран и укажите его перед тестами:

  ```bash
  Xvfb :99 -screen 0 1280x1024x24 &
  export DISPLAY=:99
  ```

- **Qt-главы (2, 3):** `run_tests.py` задаёт `QT_QPA_PLATFORM=offscreen`, и окна не показываются. Если запускаете тесты вручную, добавьте эту переменную: `QT_QPA_PLATFORM=offscreen python test_gui.py`.

Тесты логики (`shared/test_expenses.py`) экран не требуют:

```bash
cd shared && python -m unittest test_expenses
```

## Сборка в исполняемый файл

Главы 4 и 5 описывают сборку через PyInstaller. Нужный параметр `--paths ../../shared` указан в тексте главы. Без него программа собирается, но не запускается.

## Версии

| Библиотека | Версия |
|---|---|
| Python | 3.13 |
| PySide6 / PyQt6 | 6.12.1 |
| Tk (Tkinter) | 8.6 |
| customtkinter | 6.0.0 |
| ttkbootstrap | 2.2.8 |
| wxPython | 4.4.0 (wxWidgets 3.4.0) |

Версии закреплены в `requirements.txt`. Для других версий примеры могут вести себя иначе.

## Лицензия

Код распространяется по лицензии MIT: его можно запускать, менять и использовать в своих программах, в том числе коммерческих, если сохранить указание автора и текст лицензии. Полный текст — в файле [LICENSE](LICENSE).

Лицензия относится только к коду. Текст книги и обложка (папка `cover/`) под неё не подпадают, все права на них защищены.

У библиотек из книги свои лицензии. Прежде чем распространять программу, проверьте лицензию выбранной библиотеки.
