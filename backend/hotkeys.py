"""
Hotkeys Module
Горячие клавиши для быстрого управления
"""
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtCore import QObject, pyqtSignal


class HotkeysManager(QObject):
    """Менеджер горячих клавиш"""

    # Сигналы
    refresh_triggered = pyqtSignal()
    search_triggered = pyqtSignal()
    save_triggered = pyqtSignal()
    export_triggered = pyqtSignal()
    settings_triggered = pyqtSignal()
    dashboard_triggered = pyqtSignal()
    forks_triggered = pyqtSignal()
    accounts_triggered = pyqtSignal()
    live_triggered = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self._setup_hotkeys()

    def _setup_hotkeys(self):
        """Настройка горячих клавиш"""
        if not self.parent:
            return

        # F5 - Обновить
        QShortcut(
            QKeySequence("F5"),
            self.parent,
            activated=self.refresh_triggered.emit
        )

        # Ctrl+F - Поиск
        QShortcut(
            QKeySequence("Ctrl+F"),
            self.parent,
            activated=self.search_triggered.emit
        )

        # Ctrl+S - Сохранить
        QShortcut(
            QKeySequence("Ctrl+S"),
            self.parent,
            activated=self.save_triggered.emit
        )

        # Ctrl+E - Экспорт
        QShortcut(
            QKeySequence("Ctrl+E"),
            self.parent,
            activated=self.export_triggered.emit
        )

        # Ctrl+P - Настройки
        QShortcut(
            QKeySequence("Ctrl+P"),
            self.parent,
            activated=self.settings_triggered.emit
        )

        # Ctrl+1 - Dashboard
        QShortcut(
            QKeySequence("Ctrl+1"),
            self.parent,
            activated=self.dashboard_triggered.emit
        )

        # Ctrl+2 - Вилки
        QShortcut(
            QKeySequence("Ctrl+2"),
            self.parent,
            activated=self.forks_triggered.emit
        )

        # Ctrl+3 - Аккаунты
        QShortcut(
            QKeySequence("Ctrl+3"),
            self.parent,
            activated=self.accounts_triggered.emit
        )

        # Ctrl+L - LIVE
        QShortcut(
            QKeySequence("Ctrl+L"),
            self.parent,
            activated=self.live_triggered.emit
        )

        # Ctrl+Q - Выход
        QShortcut(
            QKeySequence("Ctrl+Q"),
            self.parent,
            activated=self.parent.close
        )


# Глобальный менеджер
hotkeys_manager = None


def setup_hotkeys(parent):
    """Настройка горячих клавиш"""
    global hotkeys_manager
    hotkeys_manager = HotkeysManager(parent)
    return hotkeys_manager
