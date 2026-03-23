"""
LIVE Forks Widget
Виджет LIVE вилок в стиле forking
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QFrame, QComboBox, QDoubleSpinBox,
    QPushButton, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QColor


class LiveForksWidget(QWidget):
    """Виджет LIVE вилок (как в forking)"""

    # Сигналы
    fork_selected = pyqtSignal(dict)
    refresh_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.init_ui()
        self.current_forks = []

    def init_ui(self):
        """Инициализация UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        # Верхняя панель с фильтрами
        filter_panel = self.create_filter_panel()
        layout.addWidget(filter_panel)

        # LIVE лента
        self.live_list = QListWidget()
        self.live_list.setStyleSheet("""
            QListWidget {
                background: #1e1e1e;
                color: #ffffff;
                border: none;
                outline: none;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #333;
                background: #252525;
            }
            QListWidget::item:selected {
                background: #00ff88;
                color: #000;
            }
            QListWidget::item:hover {
                background: #333;
            }
        """)
        self.live_list.itemClicked.connect(self.on_fork_clicked)
        layout.addWidget(self.live_list)

        # Статус
        status_panel = self.create_status_panel()
        layout.addWidget(status_panel)

        self.setLayout(layout)

    def create_filter_panel(self) -> QFrame:
        """Создание панели фильтров"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: #2a2a2a;
                border-bottom: 2px solid #00ff88;
            }
        """)

        layout = QHBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)

        # Вид спорта
        layout.addWidget(QLabel("⚽ Спорт:"))
        self.sport_filter = QComboBox()
        self.sport_filter.addItems([
            "Все", "Футбол", "Теннис", "Хоккей", "Баскетбол", "Волейбол"
        ])
        self.sport_filter.setStyleSheet("""
            QComboBox {
                background: #333;
                color: #fff;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 5px 10px;
            }
            QComboBox::drop-down {
                border: none;
            }
        """)
        self.sport_filter.currentTextChanged.connect(self.filter_forks)
        layout.addWidget(self.sport_filter)

        # Мин. процент
        layout.addWidget(QLabel("Мин. %:"))
        self.min_profit_filter = QDoubleSpinBox()
        self.min_profit_filter.setRange(0, 100)
        self.min_profit_filter.setValue(1.0)
        self.min_profit_filter.setSuffix(" %")
        self.min_profit_filter.setStyleSheet("""
            QDoubleSpinBox {
                background: #333;
                color: #fff;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 5px 10px;
            }
        """)
        self.min_profit_filter.valueChanged.connect(self.filter_forks)
        layout.addWidget(self.min_profit_filter)

        # БК
        layout.addWidget(QLabel("БК:"))
        self.bk_filter = QComboBox()
        self.bk_filter.addItems(["Все", "marathon", "fonbet", "pinnacle", "olimp"])
        self.bk_filter.setStyleSheet("""
            QComboBox {
                background: #333;
                color: #fff;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 5px 10px;
            }
        """)
        self.bk_filter.currentTextChanged.connect(self.filter_forks)
        layout.addWidget(self.bk_filter)

        layout.addStretch()

        # Кнопка обновления
        self.refresh_btn = QPushButton("🔄")
        self.refresh_btn.setFixedWidth(40)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background: #00ff88;
                color: #000;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background: #00cc66;
            }
            QPushButton:pressed {
                background: #009944;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_requested.emit)
        layout.addWidget(self.refresh_btn)

        panel.setLayout(layout)
        return panel

    def create_status_panel(self) -> QFrame:
        """Создание панели статуса"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: #2a2a2a;
                border-top: 1px solid #333;
            }
        """)

        layout = QHBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)

        # Статус подключения
        self.status_label = QLabel("🔴 OFFLINE")
        self.status_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.status_label.setStyleSheet("color: #ff4444;")
        layout.addWidget(self.status_label)

        # Количество вилок
        self.count_label = QLabel("📊 0 LIVE")
        self.count_label.setFont(QFont("Arial", 10))
        layout.addWidget(self.count_label)

        layout.addStretch()

        # Последнее обновление
        self.update_label = QLabel("🕐 --:--:--")
        self.update_label.setFont(QFont("Arial", 9))
        self.update_label.setStyleSheet("color: #888;")
        layout.addWidget(self.update_label)

        # Скорость
        self.speed_label = QLabel("⚡ -- сек")
        self.speed_label.setFont(QFont("Arial", 9))
        self.speed_label.setStyleSheet("color: #888;")
        layout.addWidget(self.speed_label)

        panel.setLayout(layout)
        return panel

    def on_fork_clicked(self, item: QListWidgetItem):
        """Клик по вилке"""
        row = self.live_list.row(item)
        if 0 <= row < len(self.current_forks):
            fork = self.current_forks[row]
            self.fork_selected.emit(fork)

    def update_live_forks(self, forks: list):
        """Обновление списка LIVE вилок"""
        self.current_forks = forks
        self.live_list.clear()

        for fork in forks:
            widget = self.create_fork_widget(fork)
            list_item = QListWidgetItem()
            list_item.setSizeHint(widget.sizeHint())
            self.live_list.addItem(list_item)
            self.live_list.setItemWidget(list_item, widget)

        # Обновление статуса
        self.update_status(len(forks))

    def create_fork_widget(self, fork: dict) -> QWidget:
        """Создание виджета одной вилки"""
        widget = QWidget()
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        # Спорт и лига
        sport_label = QLabel(f"⚽ {fork.get('league', 'Unknown')}")
        sport_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        sport_label.setStyleSheet("color: #00ff88;")
        layout.addWidget(sport_label)

        # Событие
        event_label = QLabel(f"{fork.get('home_team', '')} vs {fork.get('away_team', '')}")
        event_label.setFont(QFont("Arial", 10))
        layout.addWidget(event_label)

        layout.addStretch()

        # Процент
        profit = fork.get('profit', 0)
        profit_label = QLabel(f"+{profit:.2f}%")
        profit_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        
        # Цвет в зависимости от процента
        if profit >= 5.0:
            profit_label.setStyleSheet("color: #00ff88;")
        elif profit >= 3.0:
            profit_label.setStyleSheet("color: #ffaa00;")
        else:
            profit_label.setStyleSheet("color: #00d4ff;")
        
        layout.addWidget(profit_label)

        # Время жизни
        age = fork.get('age', 0)
        time_label = QLabel(f"⏱️ {age}с")
        time_label.setFont(QFont("Arial", 9))
        time_label.setStyleSheet("color: #888;")
        layout.addWidget(time_label)

        # БК
        bk_label = QLabel(f"{fork.get('bookmakers', '')}")
        bk_label.setFont(QFont("Arial", 9))
        bk_label.setStyleSheet("color: #aaa;")
        layout.addWidget(bk_label)

        widget.setLayout(layout)
        return widget

    def update_status(self, count: int):
        """Обновление статуса"""
        from datetime import datetime

        if count > 0:
            self.status_label.setText("🟢 LIVE")
            self.status_label.setStyleSheet("color: #00ff88;")
        else:
            self.status_label.setText("🔴 OFFLINE")
            self.status_label.setStyleSheet("color: #ff4444;")

        self.count_label.setText(f"📊 {count} LIVE")
        self.update_label.setText(f"🕐 {datetime.now().strftime('%H:%M:%S')}")

    def filter_forks(self):
        """Фильтрация вилок"""
        sport = self.sport_filter.currentText()
        min_profit = self.min_profit_filter.value()
        bk = self.bk_filter.currentText()

        filtered = self.current_forks

        # Фильтр по спорту
        if sport != "Все":
            filtered = [f for f in filtered if sport.lower() in f.get('sport', '').lower()]

        # Фильтр по проценту
        filtered = [f for f in filtered if f.get('profit', 0) >= min_profit]

        # Фильтр по БК
        if bk != "Все":
            filtered = [f for f in filtered if bk.lower() in f.get('bookmakers', '').lower()]

        # Обновление списка
        self.update_live_forks(filtered)

    def clear(self):
        """Очистка списка"""
        self.current_forks = []
        self.live_list.clear()
        self.update_status(0)


# Глобальный виджет
live_forks_widget = None


def get_live_forks_widget() -> LiveForksWidget:
    """Получение виджета LIVE вилок"""
    global live_forks_widget
    
    if live_forks_widget is None:
        live_forks_widget = LiveForksWidget()
    
    return live_forks_widget
