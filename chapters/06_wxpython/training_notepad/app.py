"""Блокнот на wxPython: меню, открытие и сохранение, вопрос перед закрытием."""
import wx

from notes import Document


class NotepadFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Блокнот", size=(640, 480))
        self.doc = Document()

        self._build_menu()
        self.editor = wx.TextCtrl(self, style=wx.TE_MULTILINE)
        self.editor.Bind(wx.EVT_TEXT, self.on_text)
        self.Bind(wx.EVT_CLOSE, self.on_close)
        self.update_title()

    def _build_menu(self):
        file_menu = wx.Menu()
        new_item = file_menu.Append(wx.ID_NEW, "&Новый\tCtrl+N")
        open_item = file_menu.Append(wx.ID_OPEN, "&Открыть...\tCtrl+O")
        save_item = file_menu.Append(wx.ID_SAVE, "&Сохранить\tCtrl+S")
        save_as_item = file_menu.Append(wx.ID_SAVEAS, "Сохранить &как...\tCtrl+Shift+S")
        file_menu.AppendSeparator()
        exit_item = file_menu.Append(wx.ID_EXIT, "&Выход\tCtrl+Q")

        menu_bar = wx.MenuBar()
        menu_bar.Append(file_menu, "&Файл")
        self.SetMenuBar(menu_bar)

        self.Bind(wx.EVT_MENU, self.on_new, new_item)
        self.Bind(wx.EVT_MENU, self.on_open, open_item)
        self.Bind(wx.EVT_MENU, self.on_save, save_item)
        self.Bind(wx.EVT_MENU, self.on_save_as, save_as_item)
        self.Bind(wx.EVT_MENU, lambda event: self.Close(), exit_item)

    def on_text(self, event):
        self.doc.text = self.editor.GetValue()
        self.update_title()
        event.Skip()

    def update_title(self):
        self.SetTitle(self.doc.title())

    def load_document(self, doc: Document):
        self.doc = doc
        self.editor.SetValue(doc.text)
        self.update_title()

    def confirm_discard(self) -> bool:
        """Возвращает True, если можно заменить или закрыть документ."""
        if not self.doc.dirty:
            return True
        dialog = wx.MessageDialog(self, "Сохранить изменения?", "Блокнот",
                                  wx.YES_NO | wx.CANCEL | wx.ICON_QUESTION)
        answer = dialog.ShowModal()
        dialog.Destroy()
        if answer == wx.ID_YES:
            self.on_save(None)
            return not self.doc.dirty  # если сохранение отменили, документ остался изменённым
        return answer == wx.ID_NO

    def on_new(self, event):
        if self.confirm_discard():
            self.load_document(Document())

    def on_open(self, event):
        if not self.confirm_discard():
            return
        with wx.FileDialog(self, "Открыть файл", wildcard="Текст (*.txt)|*.txt|Все файлы|*.*",
                           style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST) as dialog:
            if dialog.ShowModal() == wx.ID_CANCEL:
                return
            path = dialog.GetPath()
        self.load_document(Document.open(path))

    def on_save(self, event):
        if self.doc.path is None:
            return self.on_save_as(event)
        self.doc.save()
        self.update_title()

    def on_save_as(self, event):
        with wx.FileDialog(self, "Сохранить как", wildcard="Текст (*.txt)|*.txt",
                           style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT) as dialog:
            if dialog.ShowModal() == wx.ID_CANCEL:
                return
            path = dialog.GetPath()
        self.doc.save(path)
        self.update_title()

    def on_close(self, event):
        if self.confirm_discard():
            event.Skip()
        else:
            event.Veto()  # отменяем закрытие


def main():
    app = wx.App()
    NotepadFrame().Show()
    app.MainLoop()


if __name__ == "__main__":
    main()
