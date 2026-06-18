import sys
import os
import json
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QGroupBox, QRadioButton, QButtonGroup,
    QScrollArea, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from qt_material import apply_stylesheet


STATE_FILE = os.path.join(os.path.dirname(__file__), "state.json")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Помощник с протоколом")
        self.resize(480, 900)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.setCentralWidget(scroll)

        container = QWidget()
        scroll.setWidget(container)
        # Set background color for the whole form
        container.setStyleSheet("background-color: #6C757D;")
        # Use a grid layout with 6 columns to align elements per layout.svg
        grid = QGridLayout(container)
        grid.setContentsMargins(16, 16, 16, 16)
        grid.setSpacing(16)

        # Баннер
        banner = QLabel("Помощник с протоколом")
        banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        banner.setStyleSheet("""
            QLabel {
                background-color: #7B61FF;
                color: white;
                font-size: 20px;
                font-weight: bold;
                padding: 20px;
                border-radius: 12px;
            }
        """)
        # Banner spans all 6 columns
        grid.addWidget(banner, 0, 0, 1, 6)

        # Блоки 1-4
        self.block1 = self.create_conditions_block(
            "Метеорологические условия",
            ["Температура", "Давление", "Влажность"],
            [4, 4, 4], [4, 5, 4]
        )
        # Place block1 in left half (columns 0-2)
        grid.addWidget(self.block1, 1, 0, 1, 3)

        self.block2 = self.create_conditions_block(
            "Условия внутри помещения",
            ["Температура", "Давление", "Влажность"],
            [4, 4, 4], [4, 5, 4]
        )
        # Place block2 in right half (columns 3-5)
        grid.addWidget(self.block2, 1, 3, 1, 3)

        self.block3 = self.create_point_block()
        # Span full width
        grid.addWidget(self.block3, 2, 0, 1, 6)

        self.block4 = self.create_measure_block()
        # Span full width
        grid.addWidget(self.block4, 3, 0, 1, 6)

        # Загрузка сохранённых данных
        self.load_from_json()

    # ------------------------------------------------------------------
    # Стиль QGroupBox с приподнятым заголовком
    # ------------------------------------------------------------------
    def group_style(self, title_color="#1976D2"):
        return f"""
            QGroupBox {{
                font-weight: bold;
                font-size: 14px;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 20px;
                padding-top: 24px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 12px;
                top: -1px;   /* <<< приподнимаем заголовок */
                padding: 0 6px;
                color: {title_color};
            }}
        """

    # ------------------------------------------------------------------
    # Блоки метео и помещение
    # ------------------------------------------------------------------
    def create_conditions_block(self, title, labels, sizes_left, sizes_right):
        group = QGroupBox(title)
        group.setStyleSheet(self.group_style())
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        for i, text in enumerate(labels):
            row = QHBoxLayout()
            lbl = QLabel(text)
            lbl.setFixedWidth(100)
            row.addWidget(lbl)
            left_edit = QLineEdit()
            left_edit.setMaxLength(sizes_left[i])
            left_edit.setFixedWidth(72)
            row.addWidget(left_edit)
            dash = QLabel("-")
            dash.setFixedWidth(20)
            dash.setAlignment(Qt.AlignmentFlag.AlignCenter)
            row.addWidget(dash)
            right_edit = QLineEdit()
            right_edit.setMaxLength(sizes_right[i])
            right_edit.setFixedWidth(84 if sizes_right[i] == 5 else 72)
            row.addWidget(right_edit)
            row.addStretch()
            layout.addLayout(row)

            # Сохраняем ссылки для дальнейшего доступа и JSON
            setattr(self, f"{title}_{text}_left", left_edit)
            setattr(self, f"{title}_{text}_right", right_edit)

        return group

    # ------------------------------------------------------------------
    # Блок точки измерения
    # ------------------------------------------------------------------
    def create_point_block(self):
        group = QGroupBox("Точка измерения")
        group.setStyleSheet(self.group_style("#388E3C"))
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        # Ориентир + кнопка сохранить
        row1 = QHBoxLayout()
        lbl_orient = QLabel("Ориентир")
        lbl_orient.setFixedWidth(100)
        row1.addWidget(lbl_orient)
        self.orient_edit = QLineEdit()
        self.orient_edit.setMaxLength(32)
        row1.addWidget(self.orient_edit)
        save_btn = QPushButton("💾")
        save_btn.setFont(QFont("Segoe UI Emoji", 14))   # ← шрифт для эмодзи
        save_btn.setFixedSize(36, 36)
        save_btn.setToolTip("Сохранить ориентир")
        save_btn.clicked.connect(self.save_orient)
        row1.addWidget(save_btn)
        layout.addLayout(row1)

        # Расстояние и Азимут
        row2 = QHBoxLayout()
        lbl_dist = QLabel("Расстояние")
        lbl_dist.setFixedWidth(100)
        row2.addWidget(lbl_dist)
        self.dist_edit = QLineEdit()
        self.dist_edit.setMaxLength(4)
        self.dist_edit.setFixedWidth(72)
        row2.addWidget(self.dist_edit)
        lbl_az = QLabel("Азимут")
        lbl_az.setFixedWidth(60)
        row2.addWidget(lbl_az)
        self.azimuth_edit = QLineEdit()
        self.azimuth_edit.setMaxLength(4)
        self.azimuth_edit.setFixedWidth(72)
        row2.addWidget(self.azimuth_edit)
        row2.addStretch()
        layout.addLayout(row2)

        # Адрес
        lbl_addr = QLabel("Адрес")
        lbl_addr.setFixedWidth(100)
        layout.addWidget(lbl_addr)
        self.address_edit = QLineEdit()
        self.address_edit.setMaxLength(48)
        layout.addWidget(self.address_edit)

        # Радиокнопки
        radio_row1 = QHBoxLayout()
        self.street_radio = QRadioButton("улица")
        self.room_radio = QRadioButton("помещение")
        street_group = QButtonGroup()
        street_group.addButton(self.street_radio)
        street_group.addButton(self.room_radio)
        self.street_radio.setChecked(True)
        radio_row1.addWidget(self.street_radio)
        radio_row1.addWidget(self.room_radio)
        radio_row1.addStretch()
        layout.addLayout(radio_row1)

        radio_row2 = QHBoxLayout()
        self.with_addr_radio = QRadioButton("с адресом")
        self.without_addr_radio = QRadioButton("без адреса")
        addr_group = QButtonGroup()
        addr_group.addButton(self.with_addr_radio)
        addr_group.addButton(self.without_addr_radio)
        self.with_addr_radio.setChecked(True)
        radio_row2.addWidget(self.with_addr_radio)
        radio_row2.addWidget(self.without_addr_radio)
        radio_row2.addStretch()
        layout.addLayout(radio_row2)

        # Кнопка "Сформировать описание точки"
        self.desc_btn = QPushButton("Сформировать описание точки")
        self.desc_btn.setStyleSheet("""
            QPushButton {
                background-color: #7B61FF;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #6A52E0;
            }
        """)
        self.desc_btn.clicked.connect(self.generate_description)
        layout.addWidget(self.desc_btn)

        # Поле описания + кнопка копировать
        desc_row = QHBoxLayout()
        self.desc_edit = QLineEdit()
        self.desc_edit.setMaxLength(256)
        self.desc_edit.setReadOnly(True)
        desc_row.addWidget(self.desc_edit)
        copy_desc_btn = QPushButton("📋")
        copy_desc_btn.setFont(QFont("Segoe UI Emoji", 14))
        copy_desc_btn.setFixedSize(36, 36)
        copy_desc_btn.setToolTip("Копировать")
        copy_desc_btn.clicked.connect(lambda: self.copy_to_clipboard(self.desc_edit.text()))
        desc_row.addWidget(copy_desc_btn)
        layout.addLayout(desc_row)

        return group

    # ------------------------------------------------------------------
    # Блок измерений
    # ------------------------------------------------------------------
    def create_measure_block(self):
        group = QGroupBox("Измеренные значения")
        group.setStyleSheet(self.group_style("#E64A19"))
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        # ППЭ
        row1 = QHBoxLayout()
        lbl_ppe = QLabel("ППЭ/Напряженность")
        lbl_ppe.setFixedWidth(160)
        row1.addWidget(lbl_ppe)
        self.field1_left = QLineEdit()
        self.field1_left.setMaxLength(4)
        self.field1_left.setFixedWidth(72)
        row1.addWidget(self.field1_left)
        dash = QLabel("-")
        dash.setFixedWidth(20)
        dash.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row1.addWidget(dash)
        self.field1_right = QLineEdit()
        self.field1_right.setMaxLength(4)
        self.field1_right.setFixedWidth(72)
        row1.addWidget(self.field1_right)
        row1.addStretch()
        layout.addLayout(row1)

        calc_btn = QPushButton("🧮  Рассчитать")
        calc_btn.setFont(QFont("Segoe UI Emoji", 14))
        calc_btn.setStyleSheet("""
            QPushButton {
                background-color: #7B61FF;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #6A52E0;
            }
        """)
        calc_btn.clicked.connect(self.calculate)
        layout.addWidget(calc_btn)

        # Изм. значения + копировать
        row2 = QHBoxLayout()
        lbl_meas = QLabel("Изм. значения")
        lbl_meas.setFixedWidth(120)
        row2.addWidget(lbl_meas)
        self.meas_edit = QLineEdit()
        self.meas_edit.setMaxLength(24)
        self.meas_edit.setReadOnly(True)
        row2.addWidget(self.meas_edit)
        copy_meas_btn = QPushButton("📋")
        copy_meas_btn.setFont(QFont("Segoe UI Emoji", 14))
        copy_meas_btn.setFixedSize(36, 36)
        copy_meas_btn.clicked.connect(lambda: self.copy_to_clipboard(self.meas_edit.text()))
        row2.addWidget(copy_meas_btn)
        layout.addLayout(row2)

        # Результат + копировать
        row3 = QHBoxLayout()
        lbl_res = QLabel("Результат")
        lbl_res.setFixedWidth(120)
        row3.addWidget(lbl_res)
        self.result_edit = QLineEdit()
        self.result_edit.setMaxLength(8)
        self.result_edit.setReadOnly(True)
        row3.addWidget(self.result_edit)
        copy_res_btn = QPushButton("📋")
        copy_res_btn.setFont(QFont("Segoe UI Emoji", 14))
        copy_res_btn.setFixedSize(36, 36)
        copy_res_btn.clicked.connect(lambda: self.copy_to_clipboard(self.result_edit.text()))
        row3.addWidget(copy_res_btn)
        layout.addLayout(row3)

        # Неопределенность + копировать
        row4 = QHBoxLayout()
        lbl_unc = QLabel("Неопределенность")
        lbl_unc.setFixedWidth(120)
        row4.addWidget(lbl_unc)
        self.uncertain_edit = QLineEdit()
        self.uncertain_edit.setMaxLength(8)
        self.uncertain_edit.setReadOnly(True)
        row4.addWidget(self.uncertain_edit)
        copy_unc_btn = QPushButton("📋")
        copy_unc_btn.setFont(QFont("Segoe UI Emoji", 14))
        copy_unc_btn.setFixedSize(36, 36)
        copy_unc_btn.clicked.connect(lambda: self.copy_to_clipboard(self.uncertain_edit.text()))
        row4.addWidget(copy_unc_btn)
        layout.addLayout(row4)

        # Скопировать все
        copy_all_btn = QPushButton("Скопировать все")
        copy_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        copy_all_btn.clicked.connect(self.copy_all)
        layout.addWidget(copy_all_btn)

        return group

    # ------------------- Логика -------------------
    def generate_description(self):
        orient = self.orient_edit.text().strip()
        dist = self.dist_edit.text().strip()
        azimuth = self.azimuth_edit.text().strip()
        address = self.address_edit.text().strip()
        location = "улица" if self.street_radio.isChecked() else "помещение"
        addr_choice = "с адресом" if self.with_addr_radio.isChecked() else "без адреса"

        desc = f"Точка: {orient}, расстояние {dist} м, азимут {azimuth}°, {location}, {addr_choice}"
        if addr_choice == "с адресом" and address:
            desc += f", адрес: {address}"
        self.desc_edit.setText(desc)

    def calculate(self):
        try:
            left = float(self.field1_left.text()) if self.field1_left.text() else 0.0
            right = float(self.field1_right.text()) if self.field1_right.text() else 0.0
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Введите числовые значения в поля ППЭ.")
            return
        diff = right - left
        self.meas_edit.setText(f"{left:.2f} - {right:.2f}")
        self.result_edit.setText(f"{diff:.2f}")
        uncertainty = abs(diff) * 0.05
        self.uncertain_edit.setText(f"{uncertainty:.2f}")

    def copy_all(self):
        parts = []
        for block in [self.block1, self.block2]:
            edits = block.findChildren(QLineEdit)
            for i in range(0, len(edits), 2):
                parts.append(f"{edits[i].text()}-{edits[i+1].text()}")
        parts.append(self.desc_edit.text())
        parts.append(self.result_edit.text())
        text = "; ".join(parts)
        self.copy_to_clipboard(text)

    def save_orient(self):
        orient = self.orient_edit.text().strip()
        if orient:
            QMessageBox.information(self, "Сохранено", f"Ориентир '{orient}' сохранён.")
        else:
            QMessageBox.warning(self, "Пусто", "Введите текст ориентира.")

    @staticmethod
    def copy_to_clipboard(text):
        if text:
            QApplication.clipboard().setText(text)

    # ------------------- Сохранение / загрузка JSON -------------------
    def _gather_state(self):
        """Собирает все данные полей и радиокнопок в словарь."""
        data = {}
        # Все не-readOnly QLineEdit
        for widget in self.findChildren(QLineEdit):
            if widget.isReadOnly():
                continue
            # Формируем уникальный ключ по иерархии (можно доработать objectName)
            key = self._widget_key(widget)
            data[key] = widget.text()

        # Радиокнопки
        data["street_radio"] = self.street_radio.isChecked()
        data["with_addr_radio"] = self.with_addr_radio.isChecked()
        return data

    def save_to_json(self):
        data = self._gather_state()
        try:
            with open(STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения JSON: {e}")

    def load_from_json(self):
        if not os.path.exists(STATE_FILE):
            return
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"Ошибка чтения JSON: {e}")
            return

        # Восстанавливаем QLineEdit
        for widget in self.findChildren(QLineEdit):
            if widget.isReadOnly():
                continue
            key = self._widget_key(widget)
            if key in data:
                widget.setText(data[key])

        # Восстанавливаем радиокнопки
        if "street_radio" in data:
            self.street_radio.setChecked(data["street_radio"])
            self.room_radio.setChecked(not data["street_radio"])
        if "with_addr_radio" in data:
            self.with_addr_radio.setChecked(data["with_addr_radio"])
            self.without_addr_radio.setChecked(not data["with_addr_radio"])

    def _widget_key(self, widget):
        """Создаёт строковый ключ для виджета на основе родительских заголовков."""
        # Ищем родительский QGroupBox, берём его заголовок
        parent = widget.parent()
        group_title = ""
        while parent:
            if isinstance(parent, QGroupBox):
                group_title = parent.title()
                break
            parent = parent.parent()
        # Добавляем тип и позицию внутри группы (упрощённо)
        return f"{group_title}/{widget.__class__.__name__}_{id(widget)}"

    # Автосохранение при закрытии окна
    def closeEvent(self, event):
        self.save_to_json()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    apply_stylesheet(app, theme='light_blue.xml')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())