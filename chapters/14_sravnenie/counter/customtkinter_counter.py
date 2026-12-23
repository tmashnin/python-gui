import customtkinter as ctk

ctk.set_appearance_mode("system")


class CounterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Счётчик")
        self.geometry("260x150")
        self.count = 0

        self.label = ctk.CTkLabel(self, text="0", font=ctk.CTkFont(size=24))
        self.label.pack(pady=10)

        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack()
        ctk.CTkButton(frame, text="-1", width=70, command=lambda: self.change(-1)).pack(side="left", padx=4)
        ctk.CTkButton(frame, text="Сброс", width=70, command=self.reset).pack(side="left", padx=4)
        ctk.CTkButton(frame, text="+1", width=70, command=lambda: self.change(1)).pack(side="left", padx=4)

    def change(self, delta):
        self.count += delta
        self.label.configure(text=str(self.count))

    def reset(self):
        self.count = 0
        self.label.configure(text="0")


if __name__ == "__main__":
    CounterApp().mainloop()
