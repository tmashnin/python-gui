import tkinter as tk

root = tk.Tk()
root.title("Счётчик")
root.geometry("260x150")

count = 0
label = tk.Label(root, text="0", font=("Arial", 24))
label.pack(pady=10)

def change(delta):
    global count
    count += delta
    label.config(text=str(count))

def reset():
    global count
    count = 0
    label.config(text="0")

frame = tk.Frame(root)
frame.pack()
tk.Button(frame, text="-1", width=6, command=lambda: change(-1)).pack(side=tk.LEFT, padx=4)
tk.Button(frame, text="Сброс", width=6, command=reset).pack(side=tk.LEFT, padx=4)
tk.Button(frame, text="+1", width=6, command=lambda: change(1)).pack(side=tk.LEFT, padx=4)

root.mainloop()
