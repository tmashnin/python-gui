# Глава 15. Настольная программа вместе с ИИ

Опыт проведён 23 декабря 2026 года. Сервис: Pollinations без регистрации, модель назвалась `nemotron-lightning-3p5-30b-a3b`. На каждое задание взят один ответ. Ответы лежат без правок, вместе с ошибками.

| Задание | Ответ | Что получилось |
|---|---|---|
| `1_korotkoe.txt` | `1_korotkoe_1.md` | ответ обрезан, «Добавить» падает на `tk.DateTime` |
| `2_podrobnoe.txt` | `2_podrobnoe_1.md` | ответ обрезан, приёмка логики 11 из 21 |
| `2a_logika.txt` | `2a_logika_1.md` | ответ обрезан, приёмка логики 2 из 21 |
| `2b_okno.txt` | `2b_okno_1.md` | приёмка окна 0 из 13 |
| `2b_popravka_1.txt` | `2b_okno_2.md` | 0 из 13: главная ошибка осталась |
| `2b_popravka_2.txt` | `2b_okno_3.md` | 13 из 13, но окно неудобное |
| `3_flet_bez_versii.txt` | `3_flet_bez_versii_1.md` | 2 несуществующих имени |
| `4_flet_s_versiey.txt` | `4_flet_s_versiey_1.md` | 9 имён и ошибка отступа |
| `5_flet_s_primerom.txt` | `5_flet_s_primerom_1.md` | 2 имени |

Окно в папке `okno/` — третий ответ модели с правкой вручную.

## Повторить

```bash
pip install -r okno/requirements.txt
python priemka_app.py                 # окно из папки okno
python priemka_logic.py               # логика из shared/expenses.py

# ответ модели: достать код, добавить логику книги, проверить
python vynut.py otvety/2b_okno_1.md proba/app.py
cp okno/logic.py proba/
python priemka_app.py proba

# имена, которых нет в установленной версии Flet
pip install flet==1.1.4
python vynut.py otvety/4_flet_s_versiey_1.md proba_flet/app.py
python imena.py proba_flet/app.py flet ft
```

Своей модели задание отправляет `sprosit.py`. Бесплатный сервис отвечает не чаще раза в 45 секунд. Не отправляйте в него ключи, пароли и чужие данные.
