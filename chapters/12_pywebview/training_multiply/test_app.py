import os
os.environ.setdefault("QT_API", "pyqt6")  # выбрать PyQt6 до импорта webview

import sys
import time
import random
sys.path.insert(0, ".")
from trainer import Trainer

t = Trainer(9, rng=random.Random(3))
q = t.new_question()
assert 2 <= q["a"] <= 9 and 2 <= q["b"] <= 9
right = t.a * t.b
assert t.check("") == {"ok": None, "message": "Введите целое число", "score": "0 из 0"}
assert t.check("abc")["ok"] is None
assert t.check("-")["ok"] is None
assert t.check(f" {right} ")["ok"] is True
assert t.score() == "1 из 1"
wrong = t.check(str(right + 1))
assert wrong["ok"] is False and wrong["message"].startswith("Неверно")
assert t.score() == "1 из 2"
print("trainer logic OK")

import webview
import app as trainer_app

results = {}

def run(window):
    # Ждём, пока страница загрузится и покажет первый вопрос (а не «? × ?»)
    deadline = time.time() + 20
    while time.time() < deadline:
        text = window.evaluate_js("document.getElementById('question').textContent")
        if "×" in text and "?" not in text:
            break
        time.sleep(0.2)
    # Ответ берём из текста вопроса, как это сделал бы человек
    window.evaluate_js("""
      const [a, b] = document.getElementById('question').textContent.split(' × ').map(Number);
      document.getElementById('answer').value = String(a * b);
    """)
    window.evaluate_js("check();")
    time.sleep(1.5)
    results["after_right"] = window.evaluate_js("document.getElementById('score').textContent")
    results["message_right"] = window.evaluate_js("document.getElementById('message').textContent")
    window.evaluate_js("""
      document.getElementById('answer').value = '0';
      document.getElementById('answer').dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter'}));
    """)
    time.sleep(1.5)
    results["after_wrong"] = window.evaluate_js("document.getElementById('score').textContent")
    results["message_wrong"] = window.evaluate_js("document.getElementById('message').textContent")
    window.destroy()

w = webview.create_window("T", html=trainer_app.HTML, js_api=trainer_app.Api(), width=460, height=460)
webview.start(run, w, gui="qt")
assert results["message_right"] == "Верно!", results
assert results["after_right"] == "Верных ответов: 1 из 1", results
assert results["message_wrong"].startswith("Неверно"), results
assert results["after_wrong"] == "Верных ответов: 1 из 2", results
print("trainer window OK", results["after_wrong"])
