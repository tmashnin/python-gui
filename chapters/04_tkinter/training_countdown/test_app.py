import sys
import time
sys.path.insert(0, ".")
from countdown import Countdown

c = Countdown(3)
assert c.text() == "00:03"
c.start()
assert c.tick() is False and c.text() == "00:02"
c.pause()
assert c.tick() is False and c.text() == "00:02"  # на паузе не уменьшается
c.start()
c.tick()
assert c.tick() is True and c.text() == "00:00" and c.running is False
c.reset()
assert c.left == 3
assert Countdown(125).text() == "02:05"
print("countdown logic OK")

from app import TimerApp
app = TimerApp()
app.seconds_entry.delete(0, "end")
app.seconds_entry.insert(0, "2")
app.set_seconds()
assert app.display.cget("text") == "00:02"
app.start()
# Реальные секунды: ждём и даём Tk обработать after-вызовы
deadline = time.time() + 4
while time.time() < deadline and app.status.cget("text") != "Время вышло!":
    app.update()
    time.sleep(0.05)
assert app.display.cget("text") == "00:00", app.display.cget("text")
assert app.status.cget("text") == "Время вышло!"
app.reset()
assert app.display.cget("text") == "00:02"

app.seconds_entry.delete(0, "end")
app.seconds_entry.insert(0, "abc")
app.set_seconds()
assert app.status.cget("text") == "Введите целое число"
app.destroy()
print("timer gui OK")
