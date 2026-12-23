import os
os.environ.setdefault("QT_API", "pyqt6")  # выбрать PyQt6 до импорта webview

import webview
from trainer import Trainer

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Таблица умножения</title>
<style>
  body { font-family: Arial, sans-serif; text-align: center; margin: 24px; background: #f6f7f9; }
  #question { font-size: 42px; margin: 16px 0; }
  input { font-size: 24px; width: 120px; padding: 6px; text-align: center; }
  button { font-size: 16px; padding: 8px 18px; margin: 8px; }
  #message { min-height: 26px; font-size: 18px; margin-top: 12px; }
  .ok { color: #1a7f37; } .bad { color: #b42318; }
  #score { color: #555; margin-top: 18px; }
</style>
</head>
<body>
  <h2>Таблица умножения</h2>
  <div id="question">? × ?</div>
  <input id="answer" type="text" placeholder="ответ" autofocus>
  <br>
  <button onclick="check()">Проверить</button>
  <button onclick="next()">Новый пример</button>
  <div id="message"></div>
  <div id="score">Верных ответов: 0 из 0</div>
<script>
// Клавиша Enter проверяет ответ
document.getElementById('answer').addEventListener('keydown', (e) => {
  if (e.key === 'Enter') check();
});

async function show(q) {
  document.getElementById('question').textContent = `${q.a} × ${q.b}`;
}

async function next() {
  document.getElementById('answer').value = '';
  document.getElementById('message').textContent = '';
  await show(await window.pywebview.api.next());
  document.getElementById('answer').focus();
}

async function check() {
  const input = document.getElementById('answer');
  const result = await window.pywebview.api.check(input.value);
  const msg = document.getElementById('message');
  msg.textContent = result.message;
  msg.className = result.ok === true ? 'ok' : (result.ok === false ? 'bad' : '');
  document.getElementById('score').textContent = 'Верных ответов: ' + result.score;
  if (result.ok === true) {
    input.value = '';
    await show(await window.pywebview.api.next());
  }
}

// Первый пример при открытии страницы
window.addEventListener('pywebviewready', next);
</script>
</body>
</html>
"""


class Api:
    def __init__(self):
        self.trainer = Trainer(9)

    def next(self):
        return self.trainer.new_question()

    def check(self, answer):
        return self.trainer.check(answer)


if __name__ == "__main__":
    webview.create_window("Таблица умножения", html=HTML, js_api=Api(), width=460, height=460)
    webview.start(gui="qt")
