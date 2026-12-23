import wx


def on_greet(event):
    label.SetLabel(f"Привет, {name.GetValue() or 'мир'}!")


app = wx.App()
frame = wx.Frame(None, title="Hello wxPython", size=(320, 160))

panel = wx.Panel(frame)
label = wx.StaticText(panel, label="Введите имя и нажмите кнопку")
name = wx.TextCtrl(panel, size=(220, -1))
button = wx.Button(panel, label="Поздороваться")
button.Bind(wx.EVT_BUTTON, on_greet)

sizer = wx.BoxSizer(wx.VERTICAL)
sizer.Add(label, flag=wx.ALL | wx.ALIGN_CENTER, border=12)
sizer.Add(name, flag=wx.LEFT | wx.RIGHT | wx.ALIGN_CENTER, border=12)
sizer.Add(button, flag=wx.ALL | wx.ALIGN_CENTER, border=10)
panel.SetSizer(sizer)

frame.Show()
app.MainLoop()
