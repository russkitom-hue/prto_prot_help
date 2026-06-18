import sys
import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QGroupBox, QRadioButton, QButtonGroup,
    QScrollArea, QMessageBox, QCheckBox, QPlainTextEdit, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtTest import QTest                     # ← для имитации Ctrl+C

from logic.description import generate_description, save_orient
from logic.calculator import calculate_measurements_ui
from logic.clipboard import copy_to_clipboard
from logic.state_manager import load_state, save_state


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
        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # Баннер
        banner = QLabel("Помощник с протоколом")
        banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        banner.setStyleSheet("""
            QLabel {
                background-color: #1976D2;
                color: white;
                font-size: 20px;
                font-weight: bold;
                padding: 20px;
                border-radius: 12px;
            }
        """)
        main_layout.addWidget(banner)

        # Блок 1: Метеорологические условия
        self.block1 = self.create_conditions_block(
            "Метеорологические условия",
            ["Температура", "Давление", "Влажность"],
            [4, 4, 4], [4, 5, 4]
        )
        main_layout.addWidget(self.block1)

        # Блок 2: Условия внутри помещения (без давления)
        self.block2 = self.create_conditions_block(
            "Условия внутри помещения",
            ["Температура", "Влажность"],
            [4, 4], [4, 4]
        )
        main_layout.addWidget(self.block2)

        self.block3 = self.create_point_block()
        main_layout.addWidget(self.block3)

        self.block4 = self.create_measure_block()
        main_layout.addWidget(self.block4)

        load_state(self)

    # ------------------- UI-фабрики -------------------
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
                top: -10px;
                padding: 0 6px;
                color: {title_color};
            }}
        """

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

            setattr(self, f"{title}_{text}_left", left_edit)
            setattr(self, f"{title}_{text}_right", right_edit)

        return group

    def create_point_block(self):
        group = QGroupBox("Точка измерения")
        group.setStyleSheet(self.group_style("#388E3C"))
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        # Ориентир (без кнопки сохранения)
        row1 = QHBoxLayout()
        lbl_orient = QLabel("Ориентир")
        lbl_orient.setFixedWidth(100)
        row1.addWidget(lbl_orient)
        self.orient_edit = QLineEdit()
        self.orient_edit.setMaxLength(32)
        row1.addWidget(self.orient_edit, 1)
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

        # Радиокнопки улица/помещение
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

        # Радиокнопки с адресом / без адреса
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

        # ---- Элементы для помещения ----
        self.building_widget = QWidget()
        building_layout = QVBoxLayout(self.building_widget)
        building_layout.setContentsMargins(0, 4, 0, 0)
        building_layout.setSpacing(6)

        # Этаж / Этажность
        floor_row = QHBoxLayout()
        floor_row.addWidget(QLabel("этаж"))
        self.floor_edit = QLineEdit()
        self.floor_edit.setMaxLength(4)
        self.floor_edit.setFixedWidth(60)
        floor_row.addWidget(self.floor_edit)
        floor_row.addWidget(QLabel("этажей"))
        self.floors_edit = QLineEdit()
        self.floors_edit.setMaxLength(4)
        self.floors_edit.setFixedWidth(60)
        floor_row.addWidget(self.floors_edit)
        floor_row.addStretch()
        building_layout.addLayout(floor_row)

        # Тип здания (радиокнопки, только одна активна)
        building_type_row = QHBoxLayout()
        self.building_type_group = QButtonGroup()
        self.radio_living = QRadioButton("жилого")
        self.radio_nonliving = QRadioButton("нежилого")
        self.radio_admin = QRadioButton("административного")
        self.radio_industrial = QRadioButton("производственного")
        self.building_type_group.addButton(self.radio_living)
        self.building_type_group.addButton(self.radio_nonliving)
        self.building_type_group.addButton(self.radio_admin)
        self.building_type_group.addButton(self.radio_industrial)
        self.radio_living.setChecked(True)
        building_type_row.addWidget(self.radio_living)
        building_type_row.addWidget(self.radio_nonliving)
        building_type_row.addWidget(self.radio_admin)
        building_type_row.addWidget(self.radio_industrial)
        building_type_row.addStretch()
        building_layout.addLayout(building_type_row)

        # Флажок + дополнительное поле
        additional_row = QHBoxLayout()
        self.additional_check = QCheckBox()
        self.additional_check.setToolTip("Добавить дополнительную информацию")
        additional_row.addWidget(self.additional_check)
        self.additional_edit = QLineEdit()
        self.additional_edit.setMaxLength(32)
        self.additional_edit.setEnabled(False)
        additional_row.addWidget(self.additional_edit)
        building_layout.addLayout(additional_row)

        layout.addWidget(self.building_widget)

        # Логика видимости
        def update_building_visibility():
            self.building_widget.setVisible(self.room_radio.isChecked())
            self.building_widget.updateGeometry()
        self.street_radio.toggled.connect(update_building_visibility)
        self.room_radio.toggled.connect(update_building_visibility)
        self.building_widget.setVisible(False)

        def on_additional_toggle(checked):
            self.additional_edit.setEnabled(checked)
            if not checked:
                self.additional_edit.clear()
        self.additional_check.toggled.connect(on_additional_toggle)

        # Кнопка "Сформировать описание точки"
        self.desc_btn = QPushButton("Сформировать описание точки")
        self.desc_btn.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
        """)
        self.desc_btn.clicked.connect(self.on_generate_description)
        layout.addWidget(self.desc_btn)

        # Поле описания + кнопка копировать
        desc_row = QHBoxLayout()
        self.desc_edit = QPlainTextEdit()
        self.desc_edit.setReadOnly(True)
        self.desc_edit.setMaximumBlockCount(256)
        self.desc_edit.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.desc_edit.setFixedHeight(50)
        self.desc_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        desc_row.addWidget(self.desc_edit)
        copy_desc_btn = QPushButton("📋")
        copy_desc_btn.setFont(QFont("Segoe UI Emoji", 14))
        copy_desc_btn.setFixedSize(36, 36)
        copy_desc_btn.clicked.connect(lambda: self.copy_field_to_clipboard(self.desc_edit))
        desc_row.addWidget(copy_desc_btn)
        layout.addLayout(desc_row)

        return group

    def create_measure_block(self):
        group = QGroupBox("Измеренные значения")
        group.setStyleSheet(self.group_style("#E64A19"))
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        # Радиокнопки типа поля и погрешность
        type_row = QHBoxLayout()
        self.field_type_group = QButtonGroup()
        self.radio_e_field = QRadioButton("напряженность")
        self.radio_p_field = QRadioButton("ППЭ")
        self.field_type_group.addButton(self.radio_e_field)
        self.field_type_group.addButton(self.radio_p_field)
        self.radio_p_field.setChecked(True)
        type_row.addWidget(self.radio_e_field)
        type_row.addWidget(self.radio_p_field)

        type_row.addWidget(QLabel("неопределенность, дБ"))
        self.db_error_edit = QLineEdit()
        self.db_error_edit.setMaxLength(4)
        self.db_error_edit.setFixedWidth(60)
        self.db_error_edit.setText("2.7")
        type_row.addWidget(self.db_error_edit)
        type_row.addStretch()
        layout.addLayout(type_row)

        # Границы диапазона
        range_row = QHBoxLayout()
        lbl_range = QLabel("ППЭ/Напряженность")
        lbl_range.setFixedWidth(160)
        range_row.addWidget(lbl_range)
        self.field1_left = QLineEdit()
        self.field1_left.setMaxLength(8)
        self.field1_left.setFixedWidth(72)
        range_row.addWidget(self.field1_left)
        dash = QLabel("-")
        dash.setFixedWidth(20)
        dash.setAlignment(Qt.AlignmentFlag.AlignCenter)
        range_row.addWidget(dash)
        self.field1_right = QLineEdit()
        self.field1_right.setMaxLength(8)
        self.field1_right.setFixedWidth(72)
        range_row.addWidget(self.field1_right)
        range_row.addStretch()
        layout.addLayout(range_row)

        calc_btn = QPushButton("🧮  Рассчитать")
        calc_btn.setFont(QFont("Segoe UI Emoji", 14))
        calc_btn.setStyleSheet("""
            QPushButton {
                background-color: #E64A19;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #D84315;
            }
        """)
        calc_btn.clicked.connect(self.on_calculate)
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
        copy_meas_btn.clicked.connect(lambda: self.copy_field_to_clipboard(self.meas_edit))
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
        copy_res_btn.clicked.connect(lambda: self.copy_field_to_clipboard(self.result_edit))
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
        copy_unc_btn.clicked.connect(lambda: self.copy_field_to_clipboard(self.uncertain_edit))
        row4.addWidget(copy_unc_btn)
        layout.addLayout(row4)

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
        copy_all_btn.clicked.connect(self.on_copy_all)
        layout.addWidget(copy_all_btn)

        return group

    # ------------------- Обработчики -------------------
    def on_generate_description(self):
        generate_description(self)

    def on_calculate(self):
        field_type = 'E' if self.radio_e_field.isChecked() else 'P'
        calculate_measurements_ui(
            self.field1_left, self.field1_right,
            self.meas_edit, self.result_edit, self.uncertain_edit,
            field_type, self.db_error_edit
        )

    def copy_field_to_clipboard(self, widget):
        """Копирует текст из виджета в буфер обмена (простой текст)."""
        if isinstance(widget, QPlainTextEdit):
            text = widget.toPlainText().strip()
        else:
            text = widget.text().strip()
        if text:
            copy_to_clipboard(text)

    def on_copy_all(self):
        """Последовательное копирование 4 полей в буфер обмена как отдельных записей."""
        # Порядок: описание, изм.значения, результат, неопределённость
        fields = [self.desc_edit, self.meas_edit, self.result_edit, self.uncertain_edit]

        for widget in fields:
            widget.setFocus()
            if isinstance(widget, QPlainTextEdit):
                widget.selectAll()
            else:
                widget.selectAll()
            # Имитируем Ctrl+C — именно это добавляет запись в историю буфера обмена
            QTest.keyClick(widget, 'C', Qt.ControlModifier)

    def closeEvent(self, event):
        save_state(self)
        super().closeEvent(event)