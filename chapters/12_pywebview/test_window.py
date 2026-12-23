"""Сквозная проверка: настоящее окно, JavaScript нажимает кнопки, Python отвечает.

Нужен экран. На Linux без монитора: QT_QPA_PLATFORM=offscreen python test_window.py
"""
import os
os.environ.setdefault("QT_API", "pyqt6")  # выбрать PyQt6 до импорта webview

import tempfile
import time
from pathlib import Path

import webview

import app
from expenses import Ledger

results = {}


def run(window):
    # Ждём, пока страница построит таблицу (появится итог)
    deadline = time.time() + 20
    while time.time() < deadline:
        if window.evaluate_js("document.getElementById('total').textContent") != "":
            break
        time.sleep(0.2)
    results["start"] = window.evaluate_js("document.getElementById('total').textContent")

    window.evaluate_js("document.getElementById('amount').value = '250,50';"
                       "document.getElementById('note').value = 'Обед';"
                       "document.querySelector('#form button').click();")
    time.sleep(1.5)
    results["after_add"] = window.evaluate_js("document.getElementById('total').textContent")
    results["rows_after_add"] = window.evaluate_js("document.querySelectorAll('#rows tr').length")

    # Пустая сумма: ошибка показывается в форме, строка не добавляется
    window.evaluate_js("document.getElementById('amount').value = 'abc';"
                       "document.querySelector('#form button').click();")
    time.sleep(1.5)
    results["error"] = window.evaluate_js("document.getElementById('error').textContent")

    window.evaluate_js("document.querySelector('#rows button').click();")
    time.sleep(1.5)
    results["after_delete"] = window.evaluate_js("document.getElementById('total').textContent")
    window.destroy()


if __name__ == "__main__":
    tmp = tempfile.TemporaryDirectory()
    api = app.Api(Ledger(), Path(tmp.name) / "expenses.json")
    html = app.UI_FILE.read_text(encoding="utf-8")
    window = webview.create_window("Трекер расходов (проверка)", html=html, js_api=api,
                                   width=960, height=640)
    webview.start(run, window, gui="qt")
    tmp.cleanup()

    assert results["start"] == "Итого: 0.00", results["start"]
    assert results["after_add"] == "Итого: 250.50", results["after_add"]
    assert results["rows_after_add"] == 1, results["rows_after_add"]  # число, а не строка
    assert "Не число" in results["error"], results["error"]
    assert results["after_delete"] == "Итого: 0.00", results["after_delete"]
    print("tracker window OK")
