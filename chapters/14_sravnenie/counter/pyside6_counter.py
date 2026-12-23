import sys
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


class Counter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Счётчик")
        self.count = 0
        self.label = QLabel("0")
        self.label.setFont(QFont("Arial", 24))
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        minus = QPushButton("-1")
        reset = QPushButton("Сброс")
        plus = QPushButton("+1")
        minus.clicked.connect(lambda: self.change(-1))
        reset.clicked.connect(self.reset)
        plus.clicked.connect(lambda: self.change(1))

        buttons = QHBoxLayout()
        for b in (minus, reset, plus):
            buttons.addWidget(b)

        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        layout.addLayout(buttons)

    def change(self, delta):
        self.count += delta
        self.label.setText(str(self.count))

    def reset(self):
        self.count = 0
        self.label.setText("0")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Counter()
    window.resize(260, 150)
    window.show()
    sys.exit(app.exec())
