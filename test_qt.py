import sys
from PySide6.QtWidgets import QApplication, QLabel

app = QApplication(sys.argv)
label = QLabel("Если видишь это окно — PySide6 работает")
label.resize(300, 200)
label.show()
sys.exit(app.exec())