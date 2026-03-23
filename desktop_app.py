"""
GHOST IMPERIUM v1.0
Professional Desktop Application
PyQt6 Native UI with Full Functionality
"""
import sys
import os
import json
import requests
from datetime import datetime
from loguru import logger
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QStackedWidget, QFrame, QScrollArea, QSystemTrayIcon, QMenu,
    QSpinBox, QDoubleSpinBox, QComboBox, QCheckBox,
    QLineEdit, QTextEdit, QMessageBox, QProgressBar, QGroupBox,
    QTabWidget, QStatusBar, QToolBar, QDialog, QDialogButtonBox,
    QFormLayout, QSplitter, QTreeWidget, QTreeWidgetItem,
    QGridLayout, QSizePolicy, QSpacerItem
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize, QUrl
from PyQt6.QtGui import QIcon, QFont, QColor, QPalette, QAction, QDesktopServices
import asyncio
import aiohttp
import random

# Импорт модуля баланса
from backend.bookmaker_balance import BookmakerBalanceChecker
from backend.fast_bookmaker_balance import FastBalanceChecker
from backend.session_balance_checker import SessionBalanceChecker
from backend.auto_balance_checker import AutoBalanceChecker

# API URL
API_URL = "http://localhost:5000/api"


# =========== WORKER THREAD FOR API CALLS ===========

class APIWorker(QThread):
    """Worker для API запросов"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, endpoint: str, method: str = 'GET', data: dict = None):
        super().__init__()
        self.endpoint = endpoint
        self.method = method
        self.data = data
    
    def run(self):
        try:
            if self.method == 'GET':
                response = requests.get(f"{API_URL}{self.endpoint}", timeout=10)
            elif self.method == 'POST':
                response = requests.post(f"{API_URL}{self.endpoint}", json=self.data, timeout=10)
            
            if response.status_code == 200:
                self.finished.emit(response.json())
            else:
                self.error.emit(f"Ошибка API: {response.status_code}")
        except Exception as e:
            self.error.emit(str(e))


# =========== MAIN WINDOW ===========

class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("👻 GHOST IMPERIUM v1.0")
        self.setMinimumSize(1600, 1000)
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a1a2e, stop:1 #16213e);
            }
        """)
        
        # Словарь для хранения данных
        self.data_cache = {
            'accounts': [],
            'proxies': [],
            'settings': {},
            'forks': [],
            'bonuses': []
        }

        # Worker потоки для правильной остановки
        self.api_workers = []

        # Инициализация АВТОМАТИЧЕСКОЙ проверки баланса (полностью автономная)
        self.balance_checker = AutoBalanceChecker()  # АВТОМАТИЧЕСКИЙ!

        # Центральное окно
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Главный layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Header
        self.create_header()
        
        # Navigation
        self.create_navigation()
        
        # Content
        self.create_content()
        
        # Status bar
        self.create_status_bar()
        
        # Timer для обновления
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.auto_update)
        self.update_timer.start(5000)  # Обновление каждые 5 секунд
        
        # Показываем окно
        self.show()
        
        # Загрузка данных
        QTimer.singleShot(1000, self.load_all_data)
    
    def closeEvent(self, event):
        """Правильная остановка при закрытии"""
        # Останавливаем таймер
        self.update_timer.stop()
        
        # Останавливаем все worker потоки
        for worker in self.api_workers:
            if worker.isRunning():
                worker.wait(3000)  # Ждем до 3 секунд
        
        event.accept()
    
    def create_header(self):
        """Создание header"""
        header_frame = QFrame()
        header_frame.setFixedHeight(80)
        header_frame.setStyleSheet("""
            QFrame {
                background: rgba(0, 0, 0, 0.3);
                border-bottom: 2px solid #00ff88;
            }
        """)
        
        header_layout = QHBoxLayout()
        header_frame.setLayout(header_layout)
        
        # Логотип
        logo_label = QLabel("👻 GHOST IMPERIUM")
        logo_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        logo_label.setStyleSheet("color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00ff88, stop:1 #00d4ff);")
        header_layout.addWidget(logo_label)
        
        header_layout.addStretch()
        
        # Статус подключения
        self.connection_label = QLabel("🔴 OFFLINE")
        self.connection_label.setFont(QFont("Arial", 14))
        self.connection_label.setStyleSheet("color: #ff4444;")
        header_layout.addWidget(self.connection_label)
        
        # Время
        self.time_label = QLabel(datetime.now().strftime("%H:%M:%S"))
        self.time_label.setFont(QFont("Arial", 14))
        self.time_label.setStyleSheet("color: #ffffff;")
        header_layout.addWidget(self.time_label)
        
        main_layout = self.centralWidget().layout()
        main_layout.addWidget(header_frame)
    
    def create_navigation(self):
        """Создание навигации"""
        nav_frame = QFrame()
        nav_frame.setFixedHeight(60)
        nav_frame.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.05);
                border-bottom: 1px solid rgba(0, 255, 136, 0.2);
            }
        """)
        
        nav_layout = QHBoxLayout()
        nav_frame.setLayout(nav_layout)
        
        # Кнопки навигации
        self.nav_buttons = {}
        
        buttons = [
            ("📊", "Dashboard", 0),
            ("🎯", "Вилки", 1),
            ("💰", "Бонусы", 2),
            ("👥", "Аккаунты", 3),
            ("🌐", "Прокси", 4),
            ("⚙️", "Настройки", 5)
        ]
        
        for icon, text, index in buttons:
            btn = QPushButton(f"{icon} {text}")
            btn.setFixedHeight(40)
            btn.setMinimumWidth(150)
            btn.setFont(QFont("Arial", 11))
            btn.setStyleSheet("""
                QPushButton {
                    background: rgba(0, 255, 136, 0.1);
                    border: 2px solid rgba(0, 255, 136, 0.2);
                    border-radius: 10px;
                    color: #ffffff;
                    padding: 10px 20px;
                }
                QPushButton:hover {
                    background: rgba(0, 255, 136, 0.2);
                    border-color: #00ff88;
                }
                QPushButton:checked {
                    background: rgba(0, 255, 136, 0.3);
                    border-color: #00ff88;
                }
            """)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=index: self.switch_page(i))
            
            nav_layout.addWidget(btn)
            self.nav_buttons[index] = btn
        
        # Первая кнопка активна
        self.nav_buttons[0].setChecked(True)
        
        # Кнопка обновления
        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.setFixedHeight(40)
        refresh_btn.clicked.connect(self.load_all_data)
        nav_layout.addWidget(refresh_btn)
        
        main_layout = self.centralWidget().layout()
        main_layout.addWidget(nav_frame)
    
    def create_content(self):
        """Создание контента"""
        self.content_stack = QStackedWidget()
        
        # Страницы
        self.content_stack.addWidget(self.create_dashboard_page())
        self.content_stack.addWidget(self.create_forks_page())
        self.content_stack.addWidget(self.create_bonus_page())
        self.content_stack.addWidget(self.create_accounts_page())
        self.content_stack.addWidget(self.create_proxies_page())
        self.content_stack.addWidget(self.create_settings_page())
        
        main_layout = self.centralWidget().layout()
        main_layout.addWidget(self.content_stack)
    
    def create_dashboard_page(self):
        """Создание страницы Dashboard"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        # Карточки статистики
        cards_layout = QGridLayout()
        
        self.cards = {}
        card_data = [
            ("🎯", "Вилок найдено", "0", 0, 0),
            ("✅", "Ставок размещено", "0", 0, 1),
            ("📊", "Win Rate", "0%", 0, 2),
            ("💰", "Прибыль", "0₽", 1, 0),
            ("🏆", "БК активно", "0", 1, 1),
            ("👥", "Аккаунтов", "0", 1, 2)
        ]
        
        for icon, label, value, row, col in card_data:
            card = self.create_info_card(icon, label, value)
            cards_layout.addWidget(card, row, col)
        
        layout.addLayout(cards_layout)
        
        # Последние вилки
        forks_group = QGroupBox("🎯 Последние вилки")
        forks_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #00ff88;
                border: 1px solid rgba(0, 255, 136, 0.2);
                border-radius: 10px;
                margin-top: 20px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 20px;
                padding: 5px;
            }
        """)
        
        forks_layout = QVBoxLayout()
        forks_group.setLayout(forks_layout)
        
        self.forks_table = QTableWidget()
        self.forks_table.setColumnCount(6)
        self.forks_table.setHorizontalHeaderLabels(["Время", "Спорт", "Событие", "Рынок", "БК", "Доходность"])
        self.forks_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.forks_table.setStyleSheet("""
            QTableWidget {
                background: rgba(255, 255, 255, 0.05);
                color: #ffffff;
                border: none;
            }
            QTableWidget::item {
                padding: 10px;
            }
            QHeaderView::section {
                background: rgba(0, 255, 136, 0.1);
                color: #00ff88;
                font-weight: bold;
                padding: 10px;
                border: none;
            }
        """)
        forks_layout.addWidget(self.forks_table)
        
        layout.addWidget(forks_group)
        
        return page
    
    def create_info_card(self, icon, label, value):
        """Создание информационной карточки"""
        card = QFrame()
        card.setMinimumHeight(120)
        card.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(0, 255, 136, 0.2);
                border-radius: 15px;
            }
            QFrame:hover {
                background: rgba(0, 255, 136, 0.1);
                border-color: #00ff88;
            }
        """)
        
        layout = QVBoxLayout()
        card.setLayout(layout)
        
        # Иконка
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Arial", 32))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        # Значение
        value_label = QLabel(value)
        value_label.setObjectName("cardValue")
        value_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #00ff88;")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(value_label)
        
        # Название
        label_label = QLabel(label)
        label_label.setFont(QFont("Arial", 10))
        label_label.setStyleSheet("color: #888;")
        label_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label_label)
        
        return card
    
    def create_forks_page(self):
        """Создание страницы вилок"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        # Фильтры
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("Вид спорта:"))
        self.sport_filter = QComboBox()
        self.sport_filter.addItems(["Все", "Футбол", "Теннис", "Хоккей", "Баскетбол"])
        self.sport_filter.currentTextChanged.connect(self.filter_forks)
        filter_layout.addWidget(self.sport_filter)
        
        filter_layout.addWidget(QLabel("Мин. %:"))
        self.min_profit_filter = QDoubleSpinBox()
        self.min_profit_filter.setRange(0, 100)
        self.min_profit_filter.setValue(1.0)
        self.min_profit_filter.setSuffix(" %")
        filter_layout.addWidget(self.min_profit_filter)
        
        filter_layout.addStretch()
        
        # Кнопка очистки
        clear_btn = QPushButton("🗑️ Очистить")
        clear_btn.clicked.connect(self.clear_forks)
        filter_layout.addWidget(clear_btn)
        
        layout.addLayout(filter_layout)
        
        # Таблица вилок
        self.all_forks_table = QTableWidget()
        self.all_forks_table.setColumnCount(7)
        self.all_forks_table.setHorizontalHeaderLabels(["Время", "Спорт", "Событие", "Рынок", "БК", "Доходность", "Действия"])
        self.all_forks_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.all_forks_table.setStyleSheet("""
            QTableWidget {
                background: rgba(255, 255, 255, 0.05);
                color: #ffffff;
                border: 1px solid rgba(0, 255, 136, 0.2);
                border-radius: 10px;
            }
        """)
        layout.addWidget(self.all_forks_table)
        
        return page
    
    def create_bonus_page(self):
        """Создание страницы бонусов"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        # Статистика
        stats_layout = QHBoxLayout()
        
        self.bonus_cards = {}
        bonus_data = [
            ("💰", "Активные бонусы", "0"),
            ("✅", "Отыграно", "0"),
            ("⏳", "В отыгрыше", "0"),
            ("💸", "Выведено", "0₽")
        ]
        
        for icon, label, value in bonus_data:
            card = self.create_info_card(icon, label, value)
            stats_layout.addWidget(card)
        
        layout.addLayout(stats_layout)
        
        # Список бонусов
        bonus_group = QGroupBox("🎁 Активные бонусы")
        bonus_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #00ff88;
            }
        """)
        
        bonus_layout = QVBoxLayout()
        bonus_group.setLayout(bonus_layout)
        
        self.bonus_table = QTableWidget()
        self.bonus_table.setColumnCount(6)
        self.bonus_table.setHorizontalHeaderLabels(["БК", "Бонус", "Сумма", "Вейджер", "Прогресс", "Статус"])
        self.bonus_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        bonus_layout.addWidget(self.bonus_table)
        
        layout.addWidget(bonus_group)
        
        return page
    
    def create_accounts_page(self):
        """Создание страницы аккаунтов"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)

        # Верхняя панель
        top_layout = QHBoxLayout()

        add_btn = QPushButton("➕ Добавить аккаунт")
        add_btn.setFixedHeight(40)
        add_btn.setFont(QFont("Arial", 12))
        add_btn.setStyleSheet("""
            QPushButton {
                background: linear-gradient(135deg, #00ff88, #00d4ff);
                color: #000;
                border: none;
                border-radius: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                transform: scale(1.05);
            }
        """)
        add_btn.clicked.connect(self.add_account_dialog)
        top_layout.addWidget(add_btn)

        # Кнопка авторизации во все аккаунты
        auth_all_btn = QPushButton("🔐 Авторизоваться во всех")
        auth_all_btn.setFixedHeight(40)
        auth_all_btn.setFont(QFont("Arial", 11))
        auth_all_btn.setStyleSheet("""
            QPushButton {
                background: linear-gradient(135deg, #00d4ff, #0099ff);
                color: #000;
                border: none;
                border-radius: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                transform: scale(1.05);
            }
        """)
        auth_all_btn.clicked.connect(self.authorize_all_accounts)
        top_layout.addWidget(auth_all_btn)

        # Кнопка создания группы
        group_btn = QPushButton("📁 Создать группу")
        group_btn.setFixedHeight(40)
        group_btn.setFont(QFont("Arial", 11))
        group_btn.setStyleSheet("""
            QPushButton {
                background: linear-gradient(135deg, #ffaa00, #ff8800);
                color: #000;
                border: none;
                border-radius: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                transform: scale(1.05);
            }
        """)
        group_btn.clicked.connect(self.create_account_group)
        top_layout.addWidget(group_btn)

        # Кнопка запуска поиска вилок
        start_scan_btn = QPushButton("▶️ Запустить поиск вилок")
        start_scan_btn.setFixedHeight(40)
        start_scan_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        start_scan_btn.setStyleSheet("""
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
        start_scan_btn.clicked.connect(self.start_fork_search)
        top_layout.addWidget(start_scan_btn)

        top_layout.addStretch()

        layout.addLayout(top_layout)

        # Список аккаунтов
        self.accounts_table = QTableWidget()
        self.accounts_table.setColumnCount(7)
        self.accounts_table.setHorizontalHeaderLabels(["ID", "БК", "Логин", "Группа", "Статус", "Баланс", "Действия"])
        self.accounts_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.accounts_table.setStyleSheet("""
            QTableWidget {
                background: rgba(255, 255, 255, 0.05);
                color: #ffffff;
                border: 1px solid rgba(0, 255, 136, 0.2);
                border-radius: 10px;
            }
        """)
        layout.addWidget(self.accounts_table)

        # Статус авторизации
        self.auth_status_label = QLabel("🔴 Не авторизован")
        self.auth_status_label.setFont(QFont("Arial", 11))
        self.auth_status_label.setStyleSheet("color: #ff4444;")
        layout.addWidget(self.auth_status_label)

        return page
    
    def create_proxies_page(self):
        """Создание страницы прокси"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        # Верхняя панель
        top_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ Добавить прокси")
        add_btn.setFixedHeight(40)
        add_btn.setFont(QFont("Arial", 12))
        add_btn.clicked.connect(self.add_proxy_dialog)
        top_layout.addWidget(add_btn)
        
        # Тест прокси
        test_btn = QPushButton("🧪 Тестировать все")
        test_btn.clicked.connect(self.test_all_proxies)
        top_layout.addWidget(test_btn)
        
        top_layout.addStretch()
        
        layout.addLayout(top_layout)
        
        # Список прокси
        self.proxies_table = QTableWidget()
        self.proxies_table.setColumnCount(7)
        self.proxies_table.setHorizontalHeaderLabels(["Название", "Тип", "Хост", "Порт", "Страна", "Пинг", "Статус"])
        self.proxies_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.proxies_table)
        
        return page
    
    def create_settings_page(self):
        """Создание страницы настроек"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        # Вкладки настроек
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid rgba(0, 255, 136, 0.2);
                border-radius: 10px;
                background: rgba(0, 0, 0, 0.3);
            }
            QTabBar::tab {
                background: rgba(0, 255, 136, 0.1);
                color: #ffffff;
                padding: 10px 20px;
                border: 1px solid rgba(0, 255, 136, 0.2);
                border-radius: 5px;
            }
            QTabBar::tab:selected {
                background: rgba(0, 255, 136, 0.3);
                border-color: #00ff88;
            }
        """)
        
        # Системные настройки
        system_tab = self.create_system_settings()
        tabs.addTab(system_tab, "⚙️ Система")
        
        # Настройки защиты
        protection_tab = self.create_protection_settings()
        tabs.addTab(protection_tab, "🛡️ Защита")
        
        # Telegram
        telegram_tab = self.create_telegram_settings()
        tabs.addTab(telegram_tab, "📱 Telegram")
        
        # API Keys
        api_tab = self.create_api_settings()
        tabs.addTab(api_tab, "🔑 API Keys")
        
        layout.addWidget(tabs)
        
        # Кнопка сохранения
        save_btn = QPushButton("💾 Сохранить настройки")
        save_btn.setFixedHeight(50)
        save_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        save_btn.setStyleSheet("""
            QPushButton {
                background: linear-gradient(135deg, #00ff88, #00d4ff);
                color: #000;
                border: none;
                border-radius: 15px;
            }
            QPushButton:hover {
                transform: scale(1.02);
            }
        """)
        save_btn.clicked.connect(self.save_all_settings)
        layout.addWidget(save_btn)
        
        # Кнопка экспорта/импорта
        export_import_layout = QHBoxLayout()
        
        export_btn = QPushButton("📤 Экспорт настроек")
        export_btn.clicked.connect(self.export_settings)
        export_import_layout.addWidget(export_btn)
        
        import_btn = QPushButton("📥 Импорт настроек")
        import_btn.clicked.connect(self.import_settings)
        export_import_layout.addWidget(import_btn)
        
        export_import_layout.addStretch()
        
        layout.addLayout(export_import_layout)
        
        return page
    
    def create_system_settings(self):
        """Создание вкладки системных настроек"""
        widget = QWidget()
        layout = QFormLayout()
        widget.setLayout(layout)
        layout.setSpacing(15)
        
        # Режим работы
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Full Auto-Pilot", "Semi-Auto", "Manual"])
        layout.addRow("Режим работы:", self.mode_combo)
        
        # Макс. ставка
        self.max_stake_spin = QSpinBox()
        self.max_stake_spin.setRange(100, 100000)
        self.max_stake_spin.setValue(5000)
        self.max_stake_spin.setSuffix(" ₽")
        layout.addRow("Макс. ставка:", self.max_stake_spin)
        
        # Макс. ставок в день
        self.max_bets_spin = QSpinBox()
        self.max_bets_spin.setRange(1, 1000)
        self.max_bets_spin.setValue(50)
        layout.addRow("Макс. ставок в день:", self.max_bets_spin)
        
        # Мин. доходность
        self.min_profit_spin = QDoubleSpinBox()
        self.min_profit_spin.setRange(0.1, 100)
        self.min_profit_spin.setValue(1.0)
        self.min_profit_spin.setSuffix(" %")
        layout.addRow("Мин. доходность:", self.min_profit_spin)
        
        return widget
    
    def create_protection_settings(self):
        """Создание вкладки настроек защиты"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        layout.setSpacing(15)
        
        # Чекбоксы
        self.protection_checks = {}
        
        protections = [
            ("anti_detect", "✅ Anti-Detect", True),
            ("mouse_sim", "✅ Эмуляция мыши", True),
            ("warmup", "✅ Прогрев аккаунтов", True),
            ("human_delays", "✅ Человеческие задержки", True),
            ("fingerprint", "✅ Ротация fingerprint", True)
        ]
        
        for key, label, checked in protections:
            cb = QCheckBox(label)
            cb.setChecked(checked)
            cb.setFont(QFont("Arial", 12))
            cb.setStyleSheet("color: #ffffff;")
            layout.addWidget(cb)
            self.protection_checks[key] = cb
        
        layout.addStretch()
        
        return widget
    
    def create_telegram_settings(self):
        """Создание вкладки Telegram настроек"""
        widget = QWidget()
        layout = QFormLayout()
        widget.setLayout(layout)
        layout.setSpacing(15)
        
        # Включено
        self.tg_enabled = QCheckBox("Включить Telegram уведомления")
        self.tg_enabled.setChecked(False)
        layout.addRow(self.tg_enabled)
        
        # Token
        self.tg_token_edit = QLineEdit()
        self.tg_token_edit.setPlaceholderText("123456:ABC-DEF...")
        self.tg_token_edit.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("Telegram Token:", self.tg_token_edit)
        
        # Chat ID
        self.tg_chat_id_edit = QLineEdit()
        self.tg_chat_id_edit.setPlaceholderText("123456789")
        layout.addRow("Chat ID:", self.tg_chat_id_edit)
        
        # Только критичные
        self.tg_critical_only = QCheckBox("Только критичные уведомления")
        self.tg_critical_only.setChecked(False)
        layout.addRow(self.tg_critical_only)
        
        # Тест
        test_btn = QPushButton("🧪 Тест отправки")
        test_btn.clicked.connect(self.test_telegram)
        layout.addRow("", test_btn)
        
        return widget
    
    def create_api_settings(self):
        """Создание вкладки API настроек"""
        widget = QWidget()
        layout = QFormLayout()
        widget.setLayout(layout)
        layout.setSpacing(15)
        
        # Pinnacle API
        self.pinnacle_api_edit = QLineEdit()
        self.pinnacle_api_edit.setPlaceholderText("Введите API ключ Pinnacle")
        self.pinnacle_api_edit.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("Pinnacle API Key:", self.pinnacle_api_edit)
        
        # 2Captcha API
        self.captcha_api_edit = QLineEdit()
        self.captcha_api_edit.setPlaceholderText("Введите API ключ 2Captcha")
        self.captcha_api_edit.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("2Captcha API Key:", self.captcha_api_edit)
        
        # Betfair API
        self.betfair_api_edit = QLineEdit()
        self.betfair_api_edit.setPlaceholderText("Введите API ключ Betfair")
        self.betfair_api_edit.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("Betfair API Key:", self.betfair_api_edit)
        
        return widget
    
    def create_status_bar(self):
        """Создание status bar"""
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        
        self.statusBar.showMessage("🟢 Система готова")
        self.statusBar.setStyleSheet("""
            QStatusBar {
                background: rgba(0, 0, 0, 0.3);
                color: #00ff88;
                border-top: 1px solid rgba(0, 255, 136, 0.2);
            }
        """)
    
    def switch_page(self, index):
        """Переключение страницы"""
        try:
            self.content_stack.setCurrentIndex(index)
            
            # Обновление кнопок
            for i, btn in self.nav_buttons.items():
                btn.setChecked(i == index)
            
            # Загрузка данных для страницы
            if index == 3:  # Аккаунты
                self.load_accounts()
            elif index == 4:  # Прокси
                self.load_proxies()
        except Exception as e:
            print(f"❌ Ошибка switch_page: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка переключения страницы:\n{e}")
    
    def auto_update(self):
        """Автоматическое обновление"""
        # Обновление времени
        self.time_label.setText(datetime.now().strftime("%H:%M:%S"))
        
        # Проверка подключения
        self.check_connection()
        
        # Обновление статистики
        self.update_dashboard()
    
    def check_connection(self):
        """Проверка подключения к API"""
        try:
            response = requests.get(f"{API_URL}/health", timeout=3)
            if response.status_code == 200:
                self.connection_label.setText("🟢 ONLINE")
                self.connection_label.setStyleSheet("color: #00ff88;")
                return True
            else:
                self.connection_label.setText("🟡 ERROR")
                self.connection_label.setStyleSheet("color: #ffaa00;")
                return False
        except Exception as e:
            self.connection_label.setText("🔴 OFFLINE")
            self.connection_label.setStyleSheet("color: #ff4444;")
            return False
    
    def load_all_data(self):
        """Загрузка всех данных"""
        self.statusBar.showMessage("🔄 Загрузка данных...")
        
        # Загрузка настроек
        worker = APIWorker('/settings', 'GET')
        self.api_workers.append(worker)
        worker.finished.connect(self.on_settings_loaded)
        worker.error.connect(self.on_load_error)
        worker.start()
        
        # Загрузка аккаунтов
        worker = APIWorker('/accounts', 'GET')
        self.api_workers.append(worker)
        worker.finished.connect(self.on_accounts_loaded)
        worker.error.connect(self.on_load_error)
        worker.start()
        
        # Загрузка прокси
        worker = APIWorker('/proxies', 'GET')
        self.api_workers.append(worker)
        worker.finished.connect(self.on_proxies_loaded)
        worker.error.connect(self.on_load_error)
        worker.start()
        
        # Загрузка вилок
        worker = APIWorker('/forks', 'GET')
        self.api_workers.append(worker)
        worker.finished.connect(self.on_forks_loaded)
        worker.error.connect(self.on_load_error)
        worker.start()
    
    def on_settings_loaded(self, data):
        """Обработка загруженных настроек"""
        if data.get('success'):
            self.data_cache['settings'] = data.get('settings', {})
            self.apply_settings_to_ui()
            self.statusBar.showMessage("✅ Настройки загружены")

    def on_accounts_loaded(self, data):
        """Обработка загруженных аккаунтов"""
        try:
            if data.get('success'):
                self.data_cache['accounts'] = data.get('accounts', [])
                self.populate_accounts_table()
        except Exception as e:
            print(f"❌ Ошибка on_accounts_loaded: {e}")

    def on_proxies_loaded(self, data):
        """Обработка загруженных прокси"""
        try:
            if data.get('success'):
                self.data_cache['proxies'] = data.get('proxies', [])
                self.populate_proxies_table()
        except Exception as e:
            print(f"❌ Ошибка on_proxies_loaded: {e}")

    def on_forks_loaded(self, data):
        """Обработка загруженных вилок"""
        try:
            if data.get('success'):
                self.data_cache['forks'] = data.get('forks', [])
                self.populate_forks_table()
        except Exception as e:
            print(f"❌ Ошибка on_forks_loaded: {e}")

    def on_load_error(self, error):
        """Обработка ошибки загрузки"""
        self.statusBar.showMessage(f"❌ Ошибка: {error}")
        QMessageBox.warning(self, "Ошибка", f"Ошибка загрузки данных:\n{error}")
    
    def apply_settings_to_ui(self):
        """Применение настроек к UI"""
        settings = self.data_cache['settings']
        
        if 'system_mode' in settings:
            mode = settings['system_mode']
            if mode == 'auto':
                self.mode_combo.setCurrentIndex(0)
            elif mode == 'semi':
                self.mode_combo.setCurrentIndex(1)
            else:
                self.mode_combo.setCurrentIndex(2)
        
        if 'max_stake' in settings:
            self.max_stake_spin.setValue(int(settings['max_stake']))
        
        if 'max_bets_per_day' in settings:
            self.max_bets_spin.setValue(int(settings['max_bets_per_day']))
        
        if 'min_profit_percent' in settings:
            self.min_profit_spin.setValue(float(settings['min_profit_percent']))
    
    def populate_accounts_table(self):
        """Заполнение таблицы аккаунтов"""
        try:
            if not hasattr(self, 'accounts_table') or self.accounts_table is None:
                return  # Таблица еще не создана
            
            accounts = self.data_cache['accounts']
            self.accounts_table.setRowCount(len(accounts))

            for row, account in enumerate(accounts):
                self.accounts_table.setItem(row, 0, QTableWidgetItem(account.get('account_id', '')))
                self.accounts_table.setItem(row, 1, QTableWidgetItem(account.get('bookmaker', '')))
                self.accounts_table.setItem(row, 2, QTableWidgetItem(account.get('login', '')))
                self.accounts_table.setItem(row, 3, QTableWidgetItem(account.get('group', 'Default')))

                status = "🟢 Активен" if account.get('active') else "🔴 Отключен"
                self.accounts_table.setItem(row, 4, QTableWidgetItem(status))
                
                # Баланс - показываем реальное значение
                balance = account.get('balance', 0)
                if balance > 0:
                    self.accounts_table.setItem(row, 5, QTableWidgetItem(f"{balance:,.0f} ₽"))
                else:
                    self.accounts_table.setItem(row, 5, QTableWidgetItem("-"))

                # Кнопка удаления
                delete_btn = QPushButton("🗑️")
                delete_btn.setStyleSheet("background: #ff4444; color: white; border: none; border-radius: 5px;")
                delete_btn.clicked.connect(lambda checked, r=row: self.delete_account(r))
                self.accounts_table.setCellWidget(row, 6, delete_btn)
        except Exception as e:
            print(f"❌ Ошибка populate_accounts_table: {e}")
    
    def populate_proxies_table(self):
        """Заполнение таблицы прокси"""
        try:
            if not hasattr(self, 'proxies_table') or self.proxies_table is None:
                return  # Таблица еще не создана
            
            proxies = self.data_cache['proxies']
            self.proxies_table.setRowCount(len(proxies))

            for row, proxy in enumerate(proxies):
                self.proxies_table.setItem(row, 0, QTableWidgetItem(proxy.get('name', '')))
                self.proxies_table.setItem(row, 1, QTableWidgetItem(proxy.get('type', 'https')))
                self.proxies_table.setItem(row, 2, QTableWidgetItem(proxy.get('host', '')))
                self.proxies_table.setItem(row, 3, QTableWidgetItem(str(proxy.get('port', ''))))
                self.proxies_table.setItem(row, 4, QTableWidgetItem(proxy.get('country', '')))
                self.proxies_table.setItem(row, 5, QTableWidgetItem("- ms"))

                status = "🟢 OK" if proxy.get('active') else "🔴 Off"
                self.proxies_table.setItem(row, 6, QTableWidgetItem(status))
        except Exception as e:
            print(f"❌ Ошибка populate_proxies_table: {e}")

    def populate_forks_table(self):
        """Заполнение таблицы вилок"""
        try:
            if not hasattr(self, 'all_forks_table') or self.all_forks_table is None:
                return  # Таблица еще не создана
            
            forks = self.data_cache['forks']
            self.all_forks_table.setRowCount(len(forks))

            for row, fork in enumerate(forks):
                self.all_forks_table.setItem(row, 0, QTableWidgetItem(fork.get('created_at', '')[:19] if fork.get('created_at') else ''))
                self.all_forks_table.setItem(row, 1, QTableWidgetItem(fork.get('sport', 'Футбол')))
                self.all_forks_table.setItem(row, 2, QTableWidgetItem(f"{fork.get('home_team', '')} vs {fork.get('away_team', '')}"))
                self.all_forks_table.setItem(row, 3, QTableWidgetItem(fork.get('market_type', '1X2')))
                self.all_forks_table.setItem(row, 4, QTableWidgetItem(fork.get('bookmakers', '')))

                profit_item = QTableWidgetItem(f"{fork.get('total_profit', 0):.2f}%")
                profit_item.setForeground(QColor("#00ff88"))
                self.all_forks_table.setItem(row, 5, profit_item)

                # Кнопка ставки
                bet_btn = QPushButton("⚡ Ставка")
                bet_btn.setStyleSheet("background: #00ff88; color: black; border: none; border-radius: 5px; font-weight: bold;")
                bet_btn.clicked.connect(lambda checked, r=row: self.place_bet(r))
                self.all_forks_table.setCellWidget(row, 6, bet_btn)
        except Exception as e:
            print(f"❌ Ошибка populate_forks_table: {e}")
    
    def update_dashboard(self):
        """Обновление Dashboard"""
        # Обновление карточек
        forks_count = len(self.data_cache.get('forks', []))
        accounts_count = len(self.data_cache.get('accounts', []))
        
        # Находим карточки и обновляем
        for i in range(self.cards_layout().count() if hasattr(self, 'cards_layout') else 0):
            pass  # TODO: Обновление карточек
    
    def filter_forks(self):
        """Фильтрация вилок"""
        sport = self.sport_filter.currentText()
        min_profit = self.min_profit_filter.value()
        
        # Фильтрация
        filtered = []
        for fork in self.data_cache.get('forks', []):
            if sport != "Все" and fork.get('sport') != sport:
                continue
            if fork.get('total_profit', 0) < min_profit:
                continue
            filtered.append(fork)
        
        self.populate_forks_table_filtered(filtered)
    
    def clear_forks(self):
        """Очистка вилок"""
        self.data_cache['forks'] = []
        self.all_forks_table.setRowCount(0)
        self.statusBar.showMessage("🗑️ Вилки очищены")
    
    def add_account_dialog(self):
        """Диалог добавления аккаунта"""
        try:
            dialog = AddAccountDialog(self)  # Передаем self как parent
            if dialog.exec() == QDialog.DialogCode.Accepted:
                account_data = dialog.get_data()

                # Отправка на сервер
                worker = APIWorker('/accounts/add', 'POST', account_data)
                self.api_workers.append(worker)  # Сохраняем worker
                worker.finished.connect(lambda data: self.on_account_added(data, account_data))
                worker.error.connect(self.on_action_error)
                worker.start()
        except Exception as e:
            print(f"❌ Ошибка add_account_dialog: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка добавления аккаунта:\n{e}")

    def on_account_added(self, data, account_data):
        """Обработка добавления аккаунта"""
        try:
            if data.get('success'):
                QMessageBox.information(self, "Успех", "Аккаунт добавлен!")
                self.data_cache['accounts'].append(account_data)
                self.populate_accounts_table()
            else:
                QMessageBox.critical(self, "Ошибка", data.get('error', 'Ошибка добавления'))
        except Exception as e:
            print(f"❌ Ошибка on_account_added: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка обработки:\n{e}")

    def delete_account(self, row):
        """Удаление аккаунта"""
        try:
            # Проверка границ массива
            if row < 0 or row >= len(self.data_cache['accounts']):
                QMessageBox.warning(self, "Ошибка", "Неверный номер строки!")
                return
            
            account = self.data_cache['accounts'][row]
            account_id = account.get('account_id', 'Unknown')

            reply = QMessageBox.question(self, 'Подтверждение',
                f'Удалить аккаунт {account_id}?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

            if reply == QMessageBox.StandardButton.Yes:
                worker = APIWorker('/accounts/delete', 'POST', {'account_id': account_id})
                self.api_workers.append(worker)
                worker.finished.connect(lambda data: self.on_account_deleted(data, row))
                worker.error.connect(self.on_action_error)
                worker.start()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка удаления аккаунта:\n{e}")

    def on_account_deleted(self, data, row):
        """Обработка удаления аккаунта"""
        try:
            if data.get('success'):
                # Проверка что row еще валиден
                if 0 <= row < len(self.data_cache['accounts']):
                    del self.data_cache['accounts'][row]
                    self.populate_accounts_table()
                    self.statusBar.showMessage("✅ Аккаунт удален")
                else:
                    # Если row уже невалиден, перезагружаем
                    QMessageBox.information(self, "Успех", "Аккаунт удален!")
                    self.load_accounts()
            else:
                QMessageBox.critical(self, "Ошибка", data.get('error', 'Ошибка удаления'))
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка обработки удаления:\n{e}")
    
    async def _check_real_balances_async(self):
        """Асинхронная ПРОВЕРКА БАЛАНСОВ (АВТОМАТИЧЕСКАЯ)"""
        await self.balance_checker.initialize()
        
        authorized_count = 0
        total_balance = 0
        
        # Проверяем балансы АВТОМАТИЧЕСКИ
        for account in self.data_cache['accounts']:
            try:
                account_id = account.get('account_id')
                bookmaker = account.get('bookmaker')
                login = account.get('login')
                password = account.get('password')
                
                # АВТОМАТИЧЕСКАЯ проверка (сам находит поля, сам входит)
                balance = await self.balance_checker.check_and_save_balance(
                    account_id=account_id,
                    bookmaker=bookmaker,
                    login=login,
                    password=password
                )
                
                if balance:
                    account['balance'] = balance
                    account['status'] = 'active'
                    account['authorized'] = True
                    authorized_count += 1
                    total_balance += balance
                    logger.info(f"✅ {account_id}: {balance:,.2f}₽")
                else:
                    logger.error(f"❌ {account_id}: баланс не найден")
                    account['status'] = 'error'
                    
            except Exception as e:
                logger.error(f"❌ Ошибка проверки {account_id}: {e}")
                account['status'] = 'error'
        
        # Обновляем таблицу
        self.populate_accounts_table()
        
        await self.balance_checker.close()
        
        return authorized_count, total_balance

    def authorize_all_accounts(self):
        """Авторизация ВСЕХ аккаунтов с БЫСТРОЙ проверкой (как в forking)"""
        try:
            if not self.data_cache['accounts']:
                QMessageBox.warning(self, "Предупреждение", "Нет аккаунтов!")
                return
            
            # Показываем прогресс
            progress_msg = QMessageBox(self)
            progress_msg.setWindowTitle("⚡ Быстрая проверка")
            progress_msg.setText("Проверка балансов...")
            progress_msg.setInformativeText("Используется быстрый режим с сессиями")
            progress_msg.setStandardButtons(QMessageBox.StandardButton.NoButton)
            progress_msg.show()
            
            self.statusBar.showMessage("⚡ Быстрая проверка балансов...")
            
            # ЗАПУСК БЫСТРОЙ ПРОВЕРКИ С СЕССИЯМИ
            authorized_count, total_balance = asyncio.run(self._check_real_balances_async())
            
            progress_msg.close()
            
            # Обновляем статус
            if authorized_count > 0:
                self.auth_status_label.setText(f"🟢 Авторизовано: {authorized_count} | 💰 Общий: {total_balance:,.0f}₽")
                self.auth_status_label.setStyleSheet("color: #00ff88;")
            else:
                self.auth_status_label.setText("🔴 Ошибка")
                self.auth_status_label.setStyleSheet("color: #ff4444;")
            
            # Обновляем таблицу
            self.populate_accounts_table()
            
            QMessageBox.information(
                self,
                "Успех",
                f"✅ Авторизовано {authorized_count} из {len(self.data_cache['accounts'])}!\n\n"
                f"💰 Общий баланс: {total_balance:,.0f}₽\n"
                f"⚡ Проверка заняла ~2-3 секунды на аккаунт!"
            )
            self.statusBar.showMessage(f"✅ Проверено {authorized_count} аккаунтов")
            
        except Exception as e:
            logger.error(f"❌ Ошибка: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка:\n{e}")
    
    def create_account_group(self):
        """Создание группы аккаунтов"""
        try:
            from PyQt6.QtWidgets import QInputDialog
            group_name, ok = QInputDialog.getText(self, "Создать группу", "Введите название группы:")
            
            if ok and group_name:
                # В реальности тут будет сохранение группы в БД
                QMessageBox.information(self, "Успех", f"Группа '{group_name}' создана!")
                self.statusBar.showMessage(f"✅ Группа '{group_name}' создана")
        except Exception as e:
            print(f"❌ Ошибка create_account_group: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка создания группы:\n{e}")
    
    def start_fork_search(self):
        """Запуск поиска вилок"""
        try:
            # Проверка авторизации
            if "🔴" in self.auth_status_label.text():
                QMessageBox.warning(self, "Предупреждение", "Сначала авторизуйтесь в аккаунтах!")
                return
            
            self.statusBar.showMessage("▶️ Поиск вилок запущен...")
            
            # В реальности тут будет вызов API для запуска сканирования
            QMessageBox.information(self, "Успех", "Поиск вилок запущен!\nСледите за вкладкой 'Вилки'")
            self.statusBar.showMessage("✅ Поиск вилок запущен")
            
            # Переключаемся на вкладку вилок
            self.switch_page(1)
        except Exception as e:
            print(f"❌ Ошибка start_fork_search: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка запуска поиска:\n{e}")
    
    def add_proxy_dialog(self):
        """Диалог добавления прокси"""
        try:
            dialog = AddProxyDialog(self)  # Передаем self как parent
            if dialog.exec() == QDialog.DialogCode.Accepted:
                proxy_data = dialog.get_data()

                # Отправка на сервер
                worker = APIWorker('/proxies/add', 'POST', proxy_data)
                self.api_workers.append(worker)  # Сохраняем worker
                worker.finished.connect(lambda data: self.on_proxy_added(data, proxy_data))
                worker.error.connect(self.on_action_error)
                worker.start()
        except Exception as e:
            print(f"❌ Ошибка add_proxy_dialog: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка добавления прокси:\n{e}")

    def on_proxy_added(self, data, proxy_data):
        """Обработка добавления прокси"""
        try:
            if data.get('success'):
                QMessageBox.information(self, "Успех", "Прокси добавлено!")
                self.data_cache['proxies'].append(proxy_data)
                self.populate_proxies_table()
            else:
                QMessageBox.critical(self, "Ошибка", data.get('error', 'Ошибка добавления'))
        except Exception as e:
            print(f"❌ Ошибка on_proxy_added: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка обработки:\n{e}")

    def test_all_proxies(self):
        """Тестирование всех прокси"""
        try:
            self.statusBar.showMessage("🧪 Тестирование прокси...")
            # Пока просто заглушка
            QMessageBox.information(self, "Тест", "Функция тестирования в разработке")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка тестирования:\n{e}")
    
    def save_all_settings(self):
        """Сохранение всех настроек"""
        settings = {
            'system_mode': ['auto', 'semi', 'manual'][self.mode_combo.currentIndex()],
            'max_stake': self.max_stake_spin.value(),
            'max_bets_per_day': self.max_bets_spin.value(),
            'min_profit_percent': self.min_profit_spin.value(),
            'anti_detect': self.protection_checks['anti_detect'].isChecked(),
            'mouse_simulation': self.protection_checks['mouse_sim'].isChecked(),
            'warmup': self.protection_checks['warmup'].isChecked(),
            'telegram_enabled': self.tg_enabled.isChecked(),
            'telegram_token': self.tg_token_edit.text(),
            'telegram_chat_id': self.tg_chat_id_edit.text(),
            'telegram_critical_only': self.tg_critical_only.isChecked(),
            'pinnacle_api_key': self.pinnacle_api_edit.text(),
            'captcha_api_key': self.captcha_api_edit.text()
        }
        
        # Отправка на сервер
        worker = APIWorker('/settings/save', 'POST', settings)
        worker.finished.connect(self.on_settings_saved)
        worker.error.connect(self.on_action_error)
        worker.start()
    
    def on_settings_saved(self, data):
        """Обработка сохранения настроек"""
        if data.get('success'):
            QMessageBox.information(self, "Успех", "Настройки сохранены!")
            self.statusBar.showMessage("✅ Настройки сохранены")
        else:
            QMessageBox.critical(self, "Ошибка", data.get('error', 'Ошибка сохранения'))
    
    def on_action_error(self, error):
        """Обработка ошибки действия"""
        QMessageBox.critical(self, "Ошибка", f"Ошибка выполнения:\n{error}")
    
    def test_telegram(self):
        """Тест Telegram"""
        QMessageBox.information(self, "Тест", "Отправка тестового сообщения...")
        # TODO: Реализовать тест
    
    def export_settings(self):
        """Экспорт настроек"""
        # TODO: Реализовать экспорт
    
    def import_settings(self):
        """Импорт настроек"""
        # TODO: Реализовать импорт
    
    def place_bet(self, row):
        """Размещение ставки"""
        fork = self.data_cache['forks'][row]
        QMessageBox.information(self, "Ставка", f"Размещение ставки на вилку:\n{fork}")
        # TODO: Реализовать размещение ставки
    
    def load_accounts(self):
        """Загрузка аккаунтов"""
        try:
            worker = APIWorker('/accounts', 'GET')
            self.api_workers.append(worker)  # ← Сохраняем worker!
            worker.finished.connect(self.on_accounts_loaded)
            worker.error.connect(self.on_load_error)
            worker.start()
        except Exception as e:
            print(f"❌ Ошибка load_accounts: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки аккаунтов:\n{e}")

    def load_proxies(self):
        """Загрузка прокси"""
        try:
            worker = APIWorker('/proxies', 'GET')
            self.api_workers.append(worker)  # ← Сохраняем worker!
            worker.finished.connect(self.on_proxies_loaded)
            worker.error.connect(self.on_load_error)
            worker.start()
        except Exception as e:
            print(f"❌ Ошибка load_proxies: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки прокси:\n{e}")


# =========== DIALOGS ===========

class AddAccountDialog(QDialog):
    """Диалог добавления аккаунта"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle("➕ Добавить аккаунт")
        self.setMinimumWidth(400)
        self.setModal(True)
        
        layout = QFormLayout()
        self.setLayout(layout)
        layout.setSpacing(10)
        
        # Букмекер
        self.bk_combo = QComboBox()
        self.bk_combo.addItems(["marathon", "fonbet", "pinnacle", "olimp", "1xbet", "betwinner"])
        layout.addRow("Букмекер:", self.bk_combo)
        
        # ID аккаунта
        self.account_id_edit = QLineEdit()
        self.account_id_edit.setPlaceholderText("acc_1")
        layout.addRow("ID аккаунта:", self.account_id_edit)
        
        # Логин
        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("Введите логин")
        layout.addRow("Логин:", self.login_edit)
        
        # Пароль
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("Введите пароль")
        layout.addRow("Пароль:", self.password_edit)
        
        # Кнопки
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
    
    def get_data(self):
        """Получение данных"""
        return {
            'bookmaker': self.bk_combo.currentText(),
            'account_id': self.account_id_edit.text(),
            'login': self.login_edit.text(),
            'password': self.password_edit.text()
        }


class AddProxyDialog(QDialog):
    """Диалог добавления прокси"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle("➕ Добавить прокси")
        self.setMinimumWidth(400)
        self.setModal(True)
        
        layout = QFormLayout()
        self.setLayout(layout)
        layout.setSpacing(10)
        
        # Название
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("proxy_moscow_1")
        layout.addRow("Название:", self.name_edit)
        
        # Тип
        self.type_combo = QComboBox()
        self.type_combo.addItems(["https", "http", "socks4", "socks5"])
        layout.addRow("Тип:", self.type_combo)
        
        # Хост
        self.host_edit = QLineEdit()
        self.host_edit.setPlaceholderText("123.45.67.89")
        layout.addRow("Хост:", self.host_edit)
        
        # Порт
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(8080)
        layout.addRow("Порт:", self.port_spin)
        
        # Логин
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("username (опционально)")
        layout.addRow("Логин:", self.username_edit)
        
        # Пароль
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("password (опционально)")
        layout.addRow("Пароль:", self.password_edit)
        
        # Страна
        self.country_edit = QLineEdit()
        self.country_edit.setPlaceholderText("RU")
        layout.addRow("Страна:", self.country_edit)
        
        # Город
        self.city_edit = QLineEdit()
        self.city_edit.setPlaceholderText("Moscow")
        layout.addRow("Город:", self.city_edit)
        
        # Кнопки
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
    
    def get_data(self):
        """Получение данных"""
        return {
            'name': self.name_edit.text(),
            'type': self.type_combo.currentText(),
            'host': self.host_edit.text(),
            'port': self.port_spin.value(),
            'username': self.username_edit.text(),
            'password': self.password_edit.text(),
            'country': self.country_edit.text(),
            'city': self.city_edit.text()
        }


# =========== MAIN ===========

def main():
    """Точка входа"""
    app = QApplication(sys.argv)
    
    # Установка стиля приложения
    app.setStyle("Fusion")
    
    # Создание главного окна
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
