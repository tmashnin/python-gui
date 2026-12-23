import webview

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Счётчик</title>
<style>
  body { font-family: Arial, sans-serif; text-align: center; margin-top: 20px; }
  #count { font-size: 40px; margin-bottom: 14px; }
  button { width: 70px; padding: 6px; margin: 0 3px; }
</style>
</head>
<body>
  <div id="count">0</div>
  <button onclick="change(-1)">-1</button>
  <button onclick="reset()">Сброс</button>
  <button onclick="change(1)">+1</button>
<script>
// Python-часть хранит состояние и возвращает новое значение
async function change(delta) {
  const value = await window.pywebview.api.change(delta);
  document.getElementById('count').textContent = value;
}
async function reset() {
  const value = await window.pywebview.api.reset();
  document.getElementById('count').textContent = value;
}
</script>
</body>
</html>
"""


class Api:
    def __init__(self):
        self.count = 0

    def change(self, delta):
        self.count += delta
        return self.count

    def reset(self):
        self.count = 0
        return self.count


if __name__ == "__main__":
    webview.create_window("Счётчик", html=HTML, js_api=Api(), width=260, height=200)
    webview.start(gui="qt")
