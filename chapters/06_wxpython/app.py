"""Трекер расходов: интерфейс на wxPython. Логика — в shared/expenses.py."""
import sys
from datetime import date
from pathlib import Path

import wx

# Общая логика лежит в shared/ на два уровня выше этого файла
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
from expenses import CATEGORIES, ExpenseError, Ledger, parse_amount, parse_date  # noqa: E402

DATA_FILE = Path.home() / "expenses.json"


class TrackerFrame(wx.Frame):
    def __init__(self, ledger: Ledger | None = None, data_file: Path = DATA_FILE):
        super().__init__(None, title="Трекер расходов", size=(720, 560))
        self.ledger = ledger if ledger is not None else Ledger()
        self.data_file = data_file

        self._build_menu()
        self.CreateStatusBar()

        panel = wx.Panel(self)
        self.date_ctrl = wx.TextCtrl(panel, value=date.today().isoformat())
        self.amount_ctrl = wx.TextCtrl(panel)
        self.amount_ctrl.SetHint("Сумма")
        self.category_ctrl = wx.Choice(panel, choices=list(CATEGORIES))
        self.category_ctrl.SetSelection(0)
        self.note_ctrl = wx.TextCtrl(panel, style=wx.TE_PROCESS_ENTER)
        self.note_ctrl.SetHint("Заметка")
        self.add_button = wx.Button(panel, label="Добавить")

        self.list = wx.ListCtrl(panel, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        for col, (title, width) in enumerate(
            (("Дата", 100), ("Сумма", 90), ("Категория", 120), ("Заметка", 240))
        ):
            self.list.InsertColumn(col, title, width=width)

        self.totals_text = wx.StaticText(panel, label="")
        self.total_text = wx.StaticText(panel, label="")
        self.delete_button = wx.Button(panel, label="Удалить выбранное")

        # Форма: подписи и поля в сетке, справа кнопка
        form = wx.FlexGridSizer(cols=2, vgap=6, hgap=8)
        form.AddGrowableCol(1)
        for label, ctrl in (("Дата:", self.date_ctrl), ("Сумма:", self.amount_ctrl),
                            ("Категория:", self.category_ctrl), ("Заметка:", self.note_ctrl)):
            form.Add(wx.StaticText(panel, label=label), flag=wx.ALIGN_CENTER_VERTICAL)
            form.Add(ctrl, flag=wx.EXPAND)
        form.Add((0, 0))
        form.Add(self.add_button)

        bottom = wx.BoxSizer(wx.HORIZONTAL)
        bottom.Add(self.totals_text, proportion=1, flag=wx.ALIGN_CENTER_VERTICAL)
        bottom.Add(self.total_text, flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=10)
        bottom.Add(self.delete_button)

        root = wx.BoxSizer(wx.VERTICAL)
        root.Add(form, flag=wx.EXPAND | wx.ALL, border=10)
        root.Add(self.list, proportion=1, flag=wx.EXPAND | wx.LEFT | wx.RIGHT, border=10)
        root.Add(bottom, flag=wx.EXPAND | wx.ALL, border=10)
        panel.SetSizer(root)

        self.add_button.Bind(wx.EVT_BUTTON, self.on_add)
        self.note_ctrl.Bind(wx.EVT_TEXT_ENTER, self.on_add)
        self.delete_button.Bind(wx.EVT_BUTTON, self.on_delete)
        self.Bind(wx.EVT_CLOSE, self.on_close)
        self.refresh()

    def _build_menu(self):
        file_menu = wx.Menu()
        save_as = file_menu.Append(wx.ID_SAVEAS, "Сохранить &как...\tCtrl+Shift+S")
        file_menu.AppendSeparator()
        quit_item = file_menu.Append(wx.ID_EXIT, "&Выход\tCtrl+Q")

        menu_bar = wx.MenuBar()
        menu_bar.Append(file_menu, "&Файл")
        self.SetMenuBar(menu_bar)

        self.Bind(wx.EVT_MENU, self.on_save_as, save_as)
        self.Bind(wx.EVT_MENU, lambda event: self.Close(), quit_item)

    def on_add(self, event):
        try:
            day = parse_date(self.date_ctrl.GetValue())
            amount = parse_amount(self.amount_ctrl.GetValue())
            category = self.category_ctrl.GetStringSelection()
            self.ledger.add(day, amount, category, self.note_ctrl.GetValue())
        except ExpenseError as err:
            wx.MessageBox(str(err), "Проверьте ввод", wx.OK | wx.ICON_WARNING, self)
            return
        self.amount_ctrl.Clear()
        self.note_ctrl.Clear()
        self.amount_ctrl.SetFocus()
        self.refresh()

    def on_delete(self, event):
        row = self.list.GetFirstSelected()
        if row == -1:
            return
        # Номер строки в ListCtrl совпадает с номером записи в журнале
        self.ledger.remove(row)
        self.refresh()

    def on_save_as(self, event):
        with wx.FileDialog(self, "Сохранить расходы", wildcard="JSON (*.json)|*.json",
                           style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT) as dialog:
            if dialog.ShowModal() == wx.ID_CANCEL:
                return
            path = dialog.GetPath()
        self.export(path)

    def export(self, path: str | Path):
        self.ledger.save(path)
        self.SetStatusText(f"Сохранено: {path}")

    def refresh(self):
        self.list.DeleteAllItems()
        for row, e in enumerate(self.ledger.items):
            self.list.InsertItem(row, e.day.isoformat())
            self.list.SetItem(row, 1, str(e.amount))
            self.list.SetItem(row, 2, e.category)
            self.list.SetItem(row, 3, e.note)

        totals = self.ledger.total_by_category()
        self.totals_text.SetLabel(
            "\n".join(f"{category}: {total}" for category, total in totals.items())
            or "Пока нет расходов")
        self.total_text.SetLabel(f"Итого: {self.ledger.total()}")
        self.SetStatusText(f"Записей: {len(self.ledger.items)}")
        self.Layout()

    def on_close(self, event):
        self.ledger.save(self.data_file)
        # Skip передаёт событие дальше, и окно закрывается
        event.Skip()


def load_ledger(path: Path) -> Ledger:
    return Ledger.open(path)


def main():
    app = wx.App()
    frame = TrackerFrame(load_ledger(DATA_FILE), DATA_FILE)
    frame.Show()
    app.MainLoop()


if __name__ == "__main__":
    main()
