import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QFormLayout, QDoubleSpinBox, QSpinBox,
    QPushButton, QLabel, QVBoxLayout,
)
from PySide6.QtCore import Qt
from bmi import bmi, category


class BmiWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Калькулятор ИМТ")
        self.weight = QDoubleSpinBox()
        self.weight.setRange(20, 300)
        self.weight.setValue(70)
        self.weight.setSuffix(" кг")
        self.height = QSpinBox()
        self.height.setRange(100, 250)
        self.height.setValue(175)
        self.height.setSuffix(" см")

        form = QFormLayout()
        form.addRow("Вес:", self.weight)
        form.addRow("Рост:", self.height)

        self.result = QLabel("Введите данные и нажмите «Рассчитать»")
        self.result.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button = QPushButton("Рассчитать")
        button.clicked.connect(self.calculate)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(button)
        layout.addWidget(self.result)

    def calculate(self):
        value = bmi(self.weight.value(), self.height.value())
        self.result.setText(f"ИМТ: {value:.1f} — {category(value)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BmiWindow()
    window.resize(320, 180)
    window.show()
    sys.exit(app.exec())
