import customtkinter as ctk
from units import TO_METERS, convert, format_result

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")


class ConverterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Конвертер длины")
        self.geometry("380x300")
        units = list(TO_METERS)

        ctk.CTkLabel(self, text="Конвертер единиц длины", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(16, 8))

        self.value = ctk.CTkEntry(self, placeholder_text="Введите число", width=240)
        self.value.pack(pady=4)

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(pady=6)
        self.source = ctk.CTkOptionMenu(row, values=units, width=110)
        self.source.set("м")
        self.source.pack(side="left", padx=6)
        ctk.CTkLabel(row, text="→").pack(side="left")
        self.target = ctk.CTkOptionMenu(row, values=units, width=110)
        self.target.set("фут")
        self.target.pack(side="left", padx=6)

        ctk.CTkButton(self, text="Перевести", command=self.calculate).pack(pady=8)
        self.result = ctk.CTkLabel(self, text="Результат появится здесь", font=ctk.CTkFont(size=16))
        self.result.pack(pady=8)

    def calculate(self):
        try:
            value = float(self.value.get().replace(",", "."))
        except ValueError:
            self.result.configure(text="Введите число")
            return
        converted = convert(value, self.source.get(), self.target.get())
        self.result.configure(text=f"{format_result(value)} {self.source.get()} = "
                                   f"{format_result(converted)} {self.target.get()}")


if __name__ == "__main__":
    ConverterApp().mainloop()
