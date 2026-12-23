import tkinter as tk


def greet():
    label.config(text=f"Привет, {name.get() or 'мир'}!")


root = tk.Tk()
root.title("Hello Tkinter")
root.geometry("300x140")

label = tk.Label(root, text="Введите имя и нажмите кнопку")
label.pack(pady=10)

name = tk.Entry(root, width=24)
name.pack()

tk.Button(root, text="Поздороваться", command=greet).pack(pady=8)

root.mainloop()
