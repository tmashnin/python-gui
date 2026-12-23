"""Hello World на pywebview: страница HTML, кнопка и вызов Python из JavaScript."""
import os
os.environ.setdefault("QT_API", "pyqt6")  # выбрать PyQt6 до импорта webview

import webview

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head><meta charset="utf-8"><title>Привет, pywebview!</title></head>
<body style="font-family: Arial, sans-serif; text-align: center; margin-top: 40px;">
  <h1 id="title">Привет, мир!</h1>
  <button onclick="greet()" style="font-size: 16px; padding: 8px 16px;">Нажми меня</button>
  <script>
    async function greet() {
      // Вызов Python-метода: возвращает строку из Api.greet
      const text = await window.pywebview.api.greet();
      document.getElementById('title').textContent = text;
    }
  </script>
</body>
</html>
"""


class Api:
    def __init__(self):
        self.count = 0

    def greet(self):
        self.count += 1
        return f"Нажатий: {self.count}"


if __name__ == "__main__":
    webview.create_window("Привет, pywebview!", html=HTML, js_api=Api(), width=400, height=240)
    webview.start(gui="qt")
