"""
👻 GHOST IMPERIUM PRO - Simple UI (Stable Version)
Без демо-потока, без анимаций - просто работает
"""

import customtkinter as ctk
from datetime import datetime
import sys

# Цвета
BG_DARK = "#0a0a0f"
BG_CARD = "#12121a"
ACCENT_GREEN = "#00ff88"
ACCENT_CYAN = "#00d4ff"
TEXT_PRIMARY = "#ffffff"
TEXT_SECONDARY = "#8892b0"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


def create_accounts_panel(parent):
    """Панель аккаунтов"""
    frame = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=12)
    
    # Заголовок
    ctk.CTkLabel(
        frame, text="👥 Управление Аккаунтами",
        font=ctk.CTkFont(size=18, weight="bold"), text_color=ACCENT_GREEN
    ).pack(anchor="w", padx=20, pady=15)
    
    # Список
    list_frame = ctk.CTkScrollableFrame(frame, height=250, fg_color="transparent")
    list_frame.pack(fill="both", expand=True, padx=15, pady=10)
    
    # Добавить кнопку
    ctk.CTkButton(
        frame, text="➕ Добавить Аккаунт",
        fg_color=ACCENT_GREEN, hover_color="#00cc6a",
        text_color=BG_DARK, font=ctk.CTkFont(size=12, weight="bold"),
        width=200, height=40
    ).pack(pady=10)
    
    return frame


def create_dashboard_panel(parent):
    """Панель дашборда"""
    frame = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=12)
    
    # Заголовок
    ctk.CTkLabel(
        frame, text="📊 Дашборд",
        font=ctk.CTkFont(size=18, weight="bold"), text_color=TEXT_PRIMARY
    ).pack(anchor="w", padx=20, pady=15)
    
    # Карточки
    cards = [
        ("💰 Общий Банк", "₽150,000", ACCENT_GREEN),
        ("🎯 Активные Вилки", "12", ACCENT_CYAN),
        ("📈 Профит", "+₽25,400", ACCENT_GREEN),
        ("⚡ ROI", "2.8%", TEXT_SECONDARY),
    ]
    
    for title, value, color in cards:
        card = ctk.CTkFrame(frame, fg_color=BG_DARK, corner_radius=8)
        card.pack(fill="x", padx=15, pady=5)
        
        ctk.CTkLabel(
            card, text=title,
            font=ctk.CTkFont(size=12), text_color=TEXT_SECONDARY
        ).pack(anchor="w", padx=15, pady=(10, 0))
        
        ctk.CTkLabel(
            card, text=value,
            font=ctk.CTkFont(size=24, weight="bold"), text_color=color
        ).pack(anchor="w", padx=15, pady=(0, 10))
    
    return frame


class SimpleUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("👻 GHOST IMPERIUM PRO")
        self.geometry("1400x900")
        
        self.configure(fg_color=BG_DARK)
        
        # Создаём интерфейс
        self._create_ui()
    
    def run(self):
        """Запуск приложения"""
        self.mainloop()
    
    def _create_ui(self):
        """Создание интерфейса"""
        
        # Верхняя панель
        header = ctk.CTkFrame(self, height=70, fg_color=BG_CARD, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        ctk.CTkLabel(
            header, text="👻 GHOST IMPERIUM PRO",
            font=ctk.CTkFont(size=24, weight="bold"), text_color=ACCENT_GREEN
        ).pack(side="left", padx=20, pady=15)
        
        # Навигация
        nav = ctk.CTkFrame(self, height=50, fg_color=BG_CARD, corner_radius=0)
        nav.pack(fill="x")
        
        self.nav_buttons = []
        pages = [
            ("📊 Дашборд", self.show_dashboard),
            ("👥 Аккаунты", self.show_accounts),
            ("🎯 Сканер", self.show_scanner),
            ("⚙️ Настройки", self.show_settings),
        ]
        
        for text, cmd in pages:
            btn = ctk.CTkButton(
                nav, text=text, command=cmd,
                fg_color="transparent", hover_color=BG_CARD,
                text_color=TEXT_SECONDARY, font=ctk.CTkFont(size=13),
                width=120, height=35
            )
            btn.pack(side="left", padx=5, pady=8)
            self.nav_buttons.append(btn)
        
        # Основной контент
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Показываем дашборд
        self.show_dashboard()
    
    def clear_content(self):
        """Очистка контента"""
        for widget in self.content.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        """Показать дашборд"""
        self.clear_content()
        create_dashboard_panel(self.content).pack(fill="both", expand=True)
    
    def show_accounts(self):
        """Показать аккаунты"""
        self.clear_content()
        create_accounts_panel(self.content).pack(fill="both", expand=True)
    
    def show_scanner(self):
        """Показать сканер"""
        self.clear_content()
        
        frame = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=12)
        frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            frame, text="🎯 Сканер Вилок",
            font=ctk.CTkFont(size=18, weight="bold"), text_color=TEXT_PRIMARY
        ).pack(pady=20)
        
        ctk.CTkLabel(
            frame, text="Функция сканирования вилок",
            font=ctk.CTkFont(size=14), text_color=TEXT_SECONDARY
        ).pack()
    
    def show_settings(self):
        """Показать настройки"""
        self.clear_content()
        
        frame = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=12)
        frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            frame, text="⚙️ Настройки",
            font=ctk.CTkFont(size=18, weight="bold"), text_color=TEXT_PRIMARY
        ).pack(pady=20)
        
        # API URL
        ctk.CTkLabel(
            frame, text="API URL:",
            font=ctk.CTkFont(size=12), text_color=TEXT_SECONDARY
        ).pack(anchor="w", padx=30, pady=(20, 5))
        
        entry = ctk.CTkEntry(frame, width=300, placeholder_text="http://localhost:5000")
        entry.insert(0, "http://localhost:5000")
        entry.pack(padx=30, pady=(0, 20))


if __name__ == "__main__":
    app = SimpleUI()
    app.mainloop()
