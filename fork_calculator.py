"""
Fork Calculator Dialog
Калькулятор вилок для расчета оптимальных ставок
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, 
    QDoubleSpinBox, QPushButton, QLabel, QMessageBox,
    QGroupBox, QHBoxLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class ForkCalculatorDialog(QDialog):
    """Диалог калькулятора вилок"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("🧮 Калькулятор вилок")
        self.setMinimumWidth(500)
        self.setModal(True)

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Общая сумма ставки
        total_group = QGroupBox("💰 Общая сумма ставки")
        total_layout = QVBoxLayout()
        total_group.setLayout(total_layout)

        self.total_stake_input = QDoubleSpinBox()
        self.total_stake_input.setRange(100, 1000000)
        self.total_stake_input.setValue(10000)
        self.total_stake_input.setSuffix(" ₽")
        self.total_stake_input.setFont(QFont("Arial", 12))
        total_layout.addWidget(self.total_stake_input)

        layout.addWidget(total_group)

        # Плечо 1
        leg1_group = QGroupBox("📍 Плечо 1")
        leg1_layout = QFormLayout()
        leg1_group.setLayout(leg1_layout)

        self.leg1_odds = QDoubleSpinBox()
        self.leg1_odds.setRange(1.01, 100)
        self.leg1_odds.setValue(2.0)
        self.leg1_odds.setDecimals(2)
        leg1_layout.addRow("Коэффициент:", self.leg1_odds)

        self.leg1_bookmaker = QLineEdit()
        self.leg1_bookmaker.setPlaceholderText("Букмекер 1")
        leg1_layout.addRow("Букмекер:", self.leg1_bookmaker)

        layout.addWidget(leg1_group)

        # Плечо 2
        leg2_group = QGroupBox("📍 Плечо 2")
        leg2_layout = QFormLayout()
        leg2_group.setLayout(leg2_layout)

        self.leg2_odds = QDoubleSpinBox()
        self.leg2_odds.setRange(1.01, 100)
        self.leg2_odds.setValue(2.0)
        self.leg2_odds.setDecimals(2)
        leg2_layout.addRow("Коэффициент:", self.leg2_odds)

        self.leg2_bookmaker = QLineEdit()
        self.leg2_bookmaker.setPlaceholderText("Букмекер 2")
        leg2_layout.addRow("Букмекер:", self.leg2_bookmaker)

        layout.addWidget(leg2_group)

        # Кнопки
        calc_btn = QPushButton("🧮 Рассчитать")
        calc_btn.setFixedHeight(45)
        calc_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        calc_btn.setStyleSheet("""
            QPushButton {
                background: linear-gradient(135deg, #00ff88, #00cc66);
                color: #000;
                border: none;
                border-radius: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                transform: scale(1.05);
            }
        """)
        calc_btn.clicked.connect(self.calculate)
        layout.addWidget(calc_btn)

        # Результаты
        self.result_group = QGroupBox("📊 Результаты расчета")
        self.result_group.setVisible(False)
        result_layout = QVBoxLayout()
        self.result_group.setLayout(result_layout)

        self.result_label = QLabel()
        self.result_label.setFont(QFont("Arial", 11))
        self.result_label.setWordWrap(True)
        result_layout.addWidget(self.result_label)

        layout.addWidget(self.result_group)

    def calculate(self):
        """Расчет вилок"""
        try:
            total_stake = self.total_stake_input.value()
            odds1 = self.leg1_odds.value()
            odds2 = self.leg2_odds.value()

            # Проверка на вилку
            arb_percent = (1 / odds1) + (1 / odds2)

            if arb_percent >= 1.0:
                QMessageBox.warning(
                    self,
                    "Не вилка!",
                    f"Это не вилка! Арбитраж: {arb_percent:.4f} (должен быть < 1.0)\n\n"
                    f"Прибыль: {(1/arb_percent - 1) * 100:.2f}%"
                )
                return

            # Расчет ставок
            stake1 = (total_stake / arb_percent) / odds1
            stake2 = (total_stake / arb_percent) / odds2

            # Расчет прибыли
            profit = (stake1 * odds1) - total_stake
            profit_percent = (profit / total_stake) * 100

            # Показ результатов
            self.result_label.setText(f"""
            <b>💰 Общая сумма:</b> {total_stake:.0f}₽
            
            <b>📍 Плечо 1 ({self.leg1_bookmaker.text() or 'БК 1'}):</b>
            - Ставка: {stake1:.2f}₽ @ {odds1:.2f}
            - Выигрыш: {stake1 * odds1:.2f}₽
            
            <b>📍 Плечо 2 ({self.leg2_bookmaker.text() or 'БК 2'}):</b>
            - Ставка: {stake2:.2f}₽ @ {odds2:.2f}
            - Выигрыш: {stake2 * odds2:.2f}₽
            
            <b>✅ Прибыль:</b> {profit:.2f}₽ ({profit_percent:.2f}%)
            <b>✅ ROI:</b> {profit_percent:.2f}%
            """)

            self.result_group.setVisible(True)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка расчета:\n{e}")


class MultiLegCalculatorDialog(QDialog):
    """Калькулятор для вилок из 3+ плеч"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("🧮 Калькулятор вилок (3+ плеча)")
        self.setMinimumWidth(600)
        self.setModal(True)

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Общая сумма
        self.total_stake_input = QDoubleSpinBox()
        self.total_stake_input.setRange(100, 1000000)
        self.total_stake_input.setValue(10000)
        self.total_stake_input.setSuffix(" ₽")
        layout.addWidget(QLabel("💰 Общая сумма ставки:"))
        layout.addWidget(self.total_stake_input)

        # Плечи (динамически добавляются)
        self.legs_layout = QVBoxLayout()
        layout.addLayout(self.legs_layout)

        # Кнопка добавления плеча
        add_leg_btn = QPushButton("➕ Добавить плечо")
        add_leg_btn.clicked.connect(self.add_leg)
        layout.addWidget(add_leg_btn)

        # Кнопка расчета
        calc_btn = QPushButton("🧮 Рассчитать")
        calc_btn.setFixedHeight(45)
        calc_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        calc_btn.setStyleSheet("""
            QPushButton {
                background: linear-gradient(135deg, #00ff88, #00cc66);
                color: #000;
                border: none;
                border-radius: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                transform: scale(1.05);
            }
        """)
        calc_btn.clicked.connect(self.calculate)
        layout.addWidget(calc_btn)

        # Результаты
        self.result_label = QLabel()
        self.result_label.setFont(QFont("Arial", 11))
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)

        # Добавляем 3 плеча по умолчанию
        for i in range(3):
            self.add_leg()

    def add_leg(self):
        """Добавление плеча"""
        leg_group = QGroupBox(f"📍 Плечо {self.legs_layout.count() + 1}")
        leg_layout = QFormLayout()
        leg_group.setLayout(leg_layout)

        odds_input = QDoubleSpinBox()
        odds_input.setRange(1.01, 100)
        odds_input.setValue(2.0)
        odds_input.setDecimals(2)
        leg_layout.addRow("Коэффициент:", odds_input)

        bookmaker_input = QLineEdit()
        bookmaker_input.setPlaceholderText(f"Букмекер {self.legs_layout.count() + 1}")
        leg_layout.addRow("Букмекер:", bookmaker_input)

        self.legs_layout.addWidget(leg_group)

    def calculate(self):
        """Расчет многоплечей вилки"""
        try:
            total_stake = self.total_stake_input.value()

            # Сбор коэффициентов
            odds_list = []
            bookmakers = []

            for i in range(self.legs_layout.count()):
                leg_group = self.legs_layout.itemAt(i).widget()
                if leg_group:
                    odds_input = leg_group.findChild(QDoubleSpinBox)
                    bookmaker_input = leg_group.findChild(QLineEdit)

                    if odds_input and bookmaker_input:
                        odds_list.append(odds_input.value())
                        bookmakers.append(bookmaker_input.text())

            if len(odds_list) < 2:
                QMessageBox.warning(self, "Ошибка", "Нужно минимум 2 плеча!")
                return

            # Расчет арбитража
            arb_percent = sum(1 / odd for odd in odds_list)

            if arb_percent >= 1.0:
                QMessageBox.warning(
                    self,
                    "Не вилка!",
                    f"Это не вилка! Арбитраж: {arb_percent:.4f}"
                )
                return

            # Расчет ставок
            stakes = [(total_stake / arb_percent) / odd for odd in odds_list]

            # Расчет прибыли
            total_return = sum(stakes)
            profit = total_return - total_stake
            profit_percent = (profit / total_stake) * 100

            # Показ результатов
            result_text = f"""
            <b>💰 Общая сумма:</b> {total_stake:.0f}₽
            
            <b>📊 Плечи:</b>
            """

            for i, (stake, odd, bookmaker) in enumerate(zip(stakes, odds_list, bookmakers)):
                result_text += f"""
                <b>📍 Плечо {i+1} ({bookmaker or f'БК {i+1}'}):</b>
                - Ставка: {stake:.2f}₽ @ {odd:.2f}
                - Выигрыш: {stake * odd:.2f}₽
                """

            result_text += f"""
            
            <b>✅ Прибыль:</b> {profit:.2f}₽ ({profit_percent:.2f}%)
            <b>✅ ROI:</b> {profit_percent:.2f}%
            """

            self.result_label.setText(result_text)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка расчета:\n{e}")
