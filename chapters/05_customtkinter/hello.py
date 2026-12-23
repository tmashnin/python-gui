import customtkinter as ctk


def greet():
    label.configure(text=f"Привет, {name.get() or 'мир'}!")


app = ctk.CTk()
app.title("Hello customtkinter")
app.geometry("320x160")

label = ctk.CTkLabel(app, text="Введите имя и нажмите кнопку")
label.pack(pady=12)

name = ctk.CTkEntry(app, width=220, placeholder_text="Имя")
name.pack()

ctk.CTkButton(app, text="Поздороваться", command=greet).pack(pady=10)

app.mainloop()
