import wx


class CounterFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Счётчик", size=(260, 150))
        self.count = 0
        panel = wx.Panel(self)

        self.label = wx.StaticText(panel, label="0", style=wx.ALIGN_CENTRE_HORIZONTAL)
        self.label.SetFont(wx.Font(24, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))

        minus = wx.Button(panel, label="-1")
        reset = wx.Button(panel, label="Сброс")
        plus = wx.Button(panel, label="+1")
        minus.Bind(wx.EVT_BUTTON, lambda e: self.change(-1))
        reset.Bind(wx.EVT_BUTTON, lambda e: self.reset())
        plus.Bind(wx.EVT_BUTTON, lambda e: self.change(1))

        buttons = wx.BoxSizer(wx.HORIZONTAL)
        for b in (minus, reset, plus):
            buttons.Add(b, 1, wx.ALL, 4)

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(self.label, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(buttons, 0, wx.EXPAND)
        panel.SetSizer(sizer)
        self.Centre()

    def change(self, delta):
        self.count += delta
        self.label.SetLabel(str(self.count))

    def reset(self):
        self.count = 0
        self.label.SetLabel("0")


if __name__ == "__main__":
    app = wx.App()
    CounterFrame().Show()
    app.MainLoop()
