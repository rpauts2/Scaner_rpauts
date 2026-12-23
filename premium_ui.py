"""
👻 GHOST IMPERIUM PRO - Premium UI
Ахуенный интерфейс сканера вилок как у топовых прог
Создан: 2026-03-23
"""

import customtkinter as ctk
from tkinter import ttk
import tkinter as tk
from datetime import datetime
import threading
import json
import random
import math
import time
from typing import List, Dict, Optional

import requests

try:
    import socketio  # python-socketio
except Exception:
    socketio = None

# Устанавливаем тему
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# ============ КОНСТАНТЫ ЦВЕТОВ ============
class Colors:
    """Профессиональная цветовая палитра"""
    BG_DARK = "#0a0a0f"
    BG_CARD = "#12121a"
    BG_CARD_HOVER = "#1a1a25"
    ACCENT_GREEN = "#00ff88"
    ACCENT_CYAN = "#00d4ff"
    ACCENT_PURPLE = "#9b59b6"
    ACCENT_ORANGE = "#ff6b35"
    ACCENT_RED = "#ff4757"
    ACCENT_YELLOW = "#ffd32a"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#8892b0"
    TEXT_MUTED = "#495057"
    BORDER_GLOW = "#00ff88"
    GRADIENT_START = "#00ff88"
    GRADIENT_END = "#00d4ff"


class PremiumCard(ctk.CTkFrame):
    """Премиум карточка с эффектами"""
    
    def __init__(self, parent, title="", width=300, height=200, glow_color=Colors.ACCENT_GREEN, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.glow_color = glow_color
        self.configure(
            width=width,
            height=height,
            fg_color=Colors.BG_CARD,
            corner_radius=16,
            border_width=1,
            border_color=glow_color
        )
        
        # Эффект тени
        self._draw_shadow()
        
        # Layout
        self.grid_propagate(False)
        self.pack_propagate(False)
        
        # Заголовок
        if title:
            self.title_label = ctk.CTkLabel(
                self,
                text=title,
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                text_color=Colors.TEXT_SECONDARY
            )
            self.title_label.pack(anchor="w", padx=16, pady=(12, 0))
        
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=12, pady=8)
    
    def _draw_shadow(self):
        """Эффект свечения"""
        # Добавляем тонкую рамку для эффекта свечения
        self.configure(border_color=self.glow_color)
    
    def add_glow_animation(self):
        """Анимация свечения"""
        def animate():
            opacity = 0.3
            direction = 1
            while True:
                time.sleep(0.05)
                opacity += 0.02 * direction
                if opacity >= 1.0:
                    direction = -1
                elif opacity <= 0.3:
                    direction = 1
                try:
                    self.configure(border_color=self.glow_color)
                    self._border_opacity = opacity
                except:
                    break
        
        thread = threading.Thread(target=animate, daemon=True)
        thread.start()


class StatCard(PremiumCard):
    """Карточка статистики"""
    
    def __init__(self, parent, title, value="0", subtitle="", icon="📊", 
                 glow_color=Colors.ACCENT_GREEN, trend="neutral", **kwargs):
        super().__init__(parent, title=title, glow_color=glow_color, **kwargs)
        
        self.trend = trend
        self.icon = icon
        
        # Icon
        self.icon_label = ctk.CTkLabel(
            self.content_frame,
            text=icon,
            font=ctk.CTkFont(size=32)
        )
        self.icon_label.pack(anchor="center", pady=(10, 5))
        
        # Value
        self.value_label = ctk.CTkLabel(
            self.content_frame,
            text=value,
            font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold"),
            text_color=glow_color
        )
        self.value_label.pack(anchor="center", pady=5)
        
        # Trend indicator
        if trend != "neutral":
            trend_icon = "↑" if trend == "up" else "↓"
            trend_color = Colors.ACCENT_GREEN if trend == "up" else Colors.ACCENT_RED
            self.trend_label = ctk.CTkLabel(
                self.content_frame,
                text=f"{trend_icon} {subtitle}",
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=trend_color
            )
            self.trend_label.pack(anchor="center", pady=(0, 10))
        else:
            self.subtitle_label = ctk.CTkLabel(
                self.content_frame,
                text=subtitle,
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=Colors.TEXT_MUTED
            )
            self.subtitle_label.pack(anchor="center", pady=(0, 10))
    
    def update_value(self, new_value, new_subtitle=""):
        """Обновление значения с анимацией"""
        self.value_label.configure(text=new_value)
        if new_subtitle:
            if self.trend != "neutral":
                self.trend_label.configure(text=new_subtitle)
            else:
                self.subtitle_label.configure(text=new_subtitle)


class ForkTable(ctk.CTkFrame):
    """Таблица вилок"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        # Настраиваем grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)
        self.grid_columnconfigure(3, weight=1)
        self.grid_columnconfigure(4, weight=1)
        self.grid_columnconfigure(5, weight=1)
        self.grid_columnconfigure(6, weight=1)
        
        # Заголовок
        self.header_frame = ctk.CTkFrame(self, fg_color=Colors.BG_CARD, corner_radius=8)
        self.header_frame.grid(row=0, column=0, columnspan=7, sticky="ew", pady=(0, 8))
        self.header_frame.grid_columnconfigure((0,1,2,3,4,5,6), weight=1)
        
        headers = ["Время", "Событие", "БК 1", "КФ 1", "БК 2", "КФ 2", "Профит"]
        for i, header in enumerate(headers):
            label = ctk.CTkLabel(
                self.header_frame,
                text=header,
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                text_color=Colors.TEXT_SECONDARY
            )
            label.grid(row=0, column=i, padx=8, pady=10)
        
        # Контейнер для строк (ограничиваем)
        self.rows_frame = ctk.CTkScrollableFrame(
            self, 
            fg_color="transparent",
            scrollbar_button_color=Colors.BG_CARD,
            scrollbar_button_hover_color=Colors.ACCENT_GREEN,
            height=300
        )
        self.rows_frame.grid(row=1, column=0, columnspan=7, sticky="nsew")
        self.rows_frame.grid_columnconfigure((0,1,2,3,4,5,6), weight=1)
        
        self.forks = []
        self.max_display = 15  # Максимум отображаемых вилок
    
    def add_fork(self, fork_data: Dict):
        """Добавление вилки"""
        self.forks.insert(0, fork_data)
        if len(self.forks) > 30:  # Максимум 30 хранимых
            self.forks.pop()
        
        # Очищаем и перерисовываем
        for widget in self.rows_frame.winfo_children():
            try:
                widget.destroy()
            except:
                pass
        
        # Отображаем только последние
        for fork in self.forks[:self.max_display]:
            self._create_row(fork)
    
    def _create_row(self, fork: Dict):
        """Создание строки вилки"""
        # Цвет в зависимости от профита
        profit = fork.get('profit', 0)
        if profit >= 5:
            glow = Colors.ACCENT_GREEN
        elif profit >= 2:
            glow = Colors.ACCENT_CYAN
        elif profit >= 1:
            glow = Colors.ACCENT_YELLOW
        else:
            glow = Colors.TEXT_MUTED
        
        row = ctk.CTkFrame(
            self.rows_frame,
            fg_color=Colors.BG_CARD,
            corner_radius=6,
            border_width=1,
            border_color=glow
        )
        row.pack(fill="x", pady=2)
        
        # Данные
        data = [
            fork.get('time', '00:00'),
            fork.get('event', 'Event')[:25] + ('...' if len(fork.get('event', '')) > 25 else ''),
            fork.get('bk1', 'BK1')[:10],
            fork.get('k1', '0.00'),
            fork.get('bk2', 'BK2')[:10],
            fork.get('k2', '0.00'),
            f"{profit}%"
        ]
        
        for col, text in enumerate(data):
            label = ctk.CTkLabel(
                row,
                text=text,
                font=ctk.CTkFont(family="Consolas", size=10),
                text_color=Colors.TEXT_PRIMARY if col != 6 else glow
            )
            label.grid(row=0, column=col, padx=4, pady=6)


def map_fork_api_to_ui(fork_dict: Dict) -> Dict:
    """
    Превращает формат вилки из API в формат, который понимает `ForkTable`.
    Ожидаемые исходные поля:
    - home_team / away_team
    - start_time
    - total_profit
    - legs: [{bookmaker, odds, selection, ...}, ...]
    """
    legs = fork_dict.get("legs") or []
    leg1 = legs[0] if len(legs) > 0 else {}
    leg2 = legs[1] if len(legs) > 1 else {}

    profit = fork_dict.get("total_profit", 0) or 0

    start_time = fork_dict.get("start_time")
    time_short = "00:00"
    if isinstance(start_time, str) and start_time:
        try:
            # fromisoformat работает с ISO-строками
            dt = datetime.fromisoformat(start_time.replace("Z", "+00:00"))
            time_short = dt.strftime("%H:%M")
        except Exception:
            time_short = start_time[:5]

    event = f"{fork_dict.get('home_team', '')} vs {fork_dict.get('away_team', '')}".strip()

    def _format_odd(val) -> str:
        try:
            return f"{float(val):.2f}"
        except Exception:
            return str(val) if val is not None else "0.00"

    return {
        "profit": profit,
        "time": time_short,
        "event": event if event else "Event",
        "bk1": leg1.get("bookmaker", "BK1"),
        "k1": _format_odd(leg1.get("odds")),
        "bk2": leg2.get("bookmaker", "BK2"),
        "k2": _format_odd(leg2.get("odds")),
    }


class LiveChart(ctk.CTkCanvas):
    """Живой график"""
    
    def __init__(self, parent, width=400, height=200, line_color=Colors.ACCENT_GREEN, **kwargs):
        super().__init__(parent, width=width, height=height, **kwargs)
        
        self.line_color = line_color
        self.data_points = []
        self.max_points = 30
        self.configure(bg=Colors.BG_CARD, highlightthickness=0)
        
        # Привязываем resize
        self.bind('<Configure>', lambda e: self._draw_chart())
    
    def add_point(self, value: float):
        """Добавление точки"""
        self.data_points.append(value)
        if len(self.data_points) > self.max_points:
            self.data_points.pop(0)
        
        # Безопасная отрисовка
        try:
            self._draw_chart()
        except:
            pass
    
    def _draw_chart(self):
        """Отрисовка графика"""
        try:
            self.delete("all")
        except:
            return
        
        if len(self.data_points) < 2:
            return
        
        try:
            width = self.winfo_width() or 400
            height = self.winfo_height() or 180
        except:
            width, height = 400, 180
        
        if width < 10 or height < 10:
            return
        
        # Находим мин/макс
        min_val = min(self.data_points)
        max_val = max(self.data_points)
        range_val = max_val - min_val if max_val != min_val else 1
        
        # Сетка
        for i in range(5):
            y = height * i // 4
            self.create_line(5, y, width-5, y, fill='#2a2a3a', width=0.5)
        
        # Точки
        points = []
        n = len(self.data_points)
        for i, val in enumerate(self.data_points):
            x = 5 + (width - 10) * i // max(1, n - 1)
            y = height - 5 - ((val - min_val) / range_val) * (height - 15)
            points.append((x, y))
        
        # Линия
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i+1]
            self.create_line(x1, y1, x2, y2, fill=self.line_color, width=2)
        
        # Последняя точка
        if points:
            x, y = points[-1]
            self.create_oval(x-4, y-4, x+4, y+4, fill=self.line_color)


class AnimatedProgressBar(ctk.CTkCanvas):
    """Анимированный прогресс бар"""
    
    def __init__(self, parent, width=200, height=20, color=Colors.ACCENT_GREEN, **kwargs):
        super().__init__(parent, width=width, height=height, **kwargs)
        
        self.color = color
        self.progress = 0
        self.target_progress = 0
        self.configure(bg=Colors.BG_CARD, highlightthickness=0)
        
        self._draw()
    
    def _draw(self):
        """Отрисовка"""
        self.delete("all")
        
        width = self.winfo_width() or 200
        height = self.winfo_height() or 20
        
        # Фон
        self.create_rectangle(2, 2, width-2, height-2, fill=Colors.BG_DARK, outline=self.color, width=1)
        
        # Заполнение
        fill_width = (width - 4) * self.progress / 100
        if fill_width > 0:
            # Градиент эффект
            self.create_rectangle(3, 3, 3 + fill_width, height-3, fill=self.color, outline="")
            
            # Свечение
            glow_width = min(20, fill_width)
            self.create_rectangle(3, 3, 3 + glow_width, height-3, fill="white", outline="")
        
        # Текст
        self.create_text(width//2, height//2, text=f"{int(self.progress)}%", 
                        fill=Colors.TEXT_PRIMARY, font=("Segoe UI", 10, "bold"))
    
    def set_progress(self, value: float):
        """Установка прогресса с анимацией"""
        self.target_progress = max(0, min(100, value))
        
        def animate():
            while abs(self.progress - self.target_progress) > 0.5:
                self.progress += (self.target_progress - self.progress) * 0.2
                self._draw()
                time.sleep(0.03)
            self.progress = self.target_progress
            self._draw()
        
        threading.Thread(target=animate, daemon=True).start()


class PulseIndicator(ctk.CTkCanvas):
    """Пульсирующий индикатор статуса"""
    
    def __init__(self, parent, size=20, color=Colors.ACCENT_GREEN, **kwargs):
        super().__init__(parent, width=size, height=size, **kwargs)
        
        self.size = size
        self.color = color
        self.configure(bg=Colors.BG_CARD, highlightthickness=0)
        
        self._animate()
    
    def _animate(self):
        """Анимация пульсации"""
        def pulse():
            while True:
                for i in range(10):
                    opacity = 0.3 + (i / 10) * 0.7
                    self.delete("all")
                    
                    # Внешнее свечение
                    r = int(self.color[1:3], 16)
                    g = int(self.color[3:5], 16)
                    b = int(self.color[5:7], 16)
                    
                    glow_size = self.size // 2 + i
                    self.create_oval(
                        self.size//2 - glow_size//2,
                        self.size//2 - glow_size//2,
                        self.size//2 + glow_size//2,
                        self.size//2 + glow_size//2,
                        fill=self.color,
                        outline=""
                    )
                    
                    time.sleep(0.05)
        
        thread = threading.Thread(target=pulse, daemon=True)
        thread.start()
    
    def set_color(self, color: str):
        """Изменение цвета"""
        self.color = color


class GlowingButton(ctk.CTkButton):
    """Кнопка с эффектом свечения"""
    
    def __init__(self, parent, text="", glow_color=Colors.ACCENT_GREEN, **kwargs):
        super().__init__(parent, text=text, **kwargs)
        
        self.glow_color = glow_color
        self.configure(
            fg_color=glow_color,
            hover_color=self._lighten_color(glow_color),
            text_color=Colors.BG_DARK,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            corner_radius=8,
            height=40
        )
        
        self._start_glow_animation()
    
    @staticmethod
    def _lighten_color(hex_color: str) -> str:
        """Осветление цвета"""
        r = min(255, int(hex_color[1:3], 16) + 40)
        g = min(255, int(hex_color[3:5], 16) + 40)
        b = min(255, int(hex_color[5:7], 16) + 40)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def _start_glow_animation(self):
        """Анимация свечения при hover"""
        pass  # customtkinter уже имеет красивый hover эффект


class StatusPanel(ctk.CTkFrame):
    """Панель статуса"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_CARD, corner_radius=12, **kwargs)
        
        self.grid_columnconfigure(1, weight=1)
        
        # Иконка статуса
        self.status_indicator = PulseIndicator(self, size=24, color=Colors.ACCENT_GREEN)
        self.status_indicator.grid(row=0, column=0, padx=12, pady=12)
        
        # Текст статуса
        self.status_label = ctk.CTkLabel(
            self,
            text="Система активна",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.status_label.grid(row=0, column=1, sticky="w", pady=12)
        
        # Время
        self.time_label = ctk.CTkLabel(
            self,
            text=datetime.now().strftime("%H:%M:%S"),
            font=ctk.CTkFont(family="Consolas", size=14),
            text_color=Colors.TEXT_SECONDARY
        )
        self.time_label.grid(row=0, column=2, padx=12, pady=12)
    
    def set_status(self, text: str, color: str = Colors.ACCENT_GREEN):
        """Установка статуса"""
        self.status_label.configure(text=text)
        self.status_indicator.set_color(color)
    
    def update_time(self):
        """Обновление времени"""
        self.time_label.configure(text=datetime.now().strftime("%H:%M:%S"))


class BookmakerCard(ctk.CTkFrame):
    """Карточка букмекера"""
    
    def __init__(self, parent, name="BK", balance=0, profit=0, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_CARD, corner_radius=12, **kwargs)
        
        self.name = name
        self.balance = balance
        self.profit = profit
        
        # Цвет в зависимости от профита
        if profit > 0:
            glow = Colors.ACCENT_GREEN
        elif profit < 0:
            glow = Colors.ACCENT_RED
        else:
            glow = Colors.TEXT_MUTED
        
        self.configure(border_width=2, border_color=glow)
        
        self._build_ui()
    
    def _build_ui(self):
        """Построение UI"""
        # Название
        name_label = ctk.CTkLabel(
            self,
            text=f"🏦 {self.name.upper()}",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        name_label.pack(anchor="w", padx=16, pady=(12, 5))
        
        # Баланс
        self.balance_label = ctk.CTkLabel(
            self,
            text=f"Баланс: {self.balance:,.0f} ₽",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=Colors.TEXT_SECONDARY
        )
        self.balance_label.pack(anchor="w", padx=16)
        
        # Профит
        profit_color = Colors.ACCENT_GREEN if self.profit >= 0 else Colors.ACCENT_RED
        profit_icon = "📈" if self.profit >= 0 else "📉"
        self.profit_label = ctk.CTkLabel(
            self,
            text=f"{profit_icon} Профит: {self.profit:+,.0f} ₽",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=profit_color
        )
        self.profit_label.pack(anchor="w", padx=16, pady=(5, 12))
    
    def update(self, balance: float, profit: float):
        """Обновление данных"""
        self.balance = balance
        self.profit = profit
        self._build_ui()


class PremiumUI(ctk.CTk):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        
        # Конфигурация окна
        self.title("👻 GHOST IMPERIUM PRO - Сканер Вилок")
        self.geometry("1600x1000")
        self.minsize(1400, 900)
        
        # Фон
        self.configure(fg_color=Colors.BG_DARK)
        
        # Главный layout:
        # row=0 header (fixed), row=1 content (expand), row=2 status bar (fixed)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)

        # ---- Backend integration (инициализируем до построения UI, т.к. dashboard читает кэш) ----
        self.api_base_url = "http://localhost:5000/api"
        self.socket_url = "http://localhost:5000"
        self._forks_cache_raw = []
        self._forks_seen = 0
        self._api_stop_event = threading.Event()
        self._socket_client = None
        self._status_poller_thread = None
        
        # Создаем интерфейс
        self._create_sidebar()
        self._create_header()
        self._create_main_content()
        self._create_status_bar()

        self._start_api_integration()
        
        # Демо данные ОТКЛЮЧЕНЫ (для стабильности UI)
        # self._start_demo()
    
    def run(self):
        """Запуск приложения"""
        self.mainloop()
    
    def _create_sidebar(self):
        """Боковая панель"""
        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            fg_color=Colors.BG_CARD,
            corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)
        
        # Логотип
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=20, pady=20)
        
        logo_label = ctk.CTkLabel(
            logo_frame,
            text="👻",
            font=ctk.CTkFont(size=48)
        )
        logo_label.pack()
        
        title_label = ctk.CTkLabel(
            logo_frame,
            text="GHOST\nIMPERIUM",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=Colors.ACCENT_GREEN
        )
        title_label.pack()
        
        version_label = ctk.CTkLabel(
            logo_frame,
            text="v2.0 PRO",
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color=Colors.TEXT_MUTED
        )
        version_label.pack()
        
        # Разделитель
        separator = ctk.CTkFrame(self.sidebar, height=2, fg_color=Colors.ACCENT_GREEN)
        separator.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        # Меню навигации
        nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_frame.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        
        nav_items = [
            ("📊", "Дашборд", self._show_dashboard),
            ("👥", "Аккаунты", self._show_accounts),
            ("🎯", "Сканер Вилок", self._show_scanner),
            ("💰", "Букмекеры", self._show_bookmakers),
            ("📈", "Экспрессы", self._show_express),
            ("🎁", "Бонусы", self._show_bonuses),
            ("⚙️", "Настройки", self._show_settings),
        ]
        
        self.nav_buttons = []
        for i, (icon, text, callback) in enumerate(nav_items):
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {icon}  {text}",
                command=callback,
                fg_color="transparent",
                hover_color=Colors.BG_CARD_HOVER,
                text_color=Colors.TEXT_SECONDARY,
                font=ctk.CTkFont(family="Segoe UI", size=14),
                anchor="w",
                height=45,
                corner_radius=8
            )
            btn.pack(fill="x", pady=2)
            self.nav_buttons.append(btn)
        
        # Разделитель
        separator2 = ctk.CTkFrame(self.sidebar, height=2, fg_color=Colors.TEXT_MUTED)
        separator2.grid(row=8, column=0, padx=20, pady=10, sticky="ew")
        
        # Статус подключения
        self.connection_frame = ctk.CTkFrame(self.sidebar, fg_color=Colors.BG_DARK, corner_radius=8)
        self.connection_frame.grid(row=9, column=0, padx=15, pady=10, sticky="ew")
        
        conn_label = ctk.CTkLabel(
            self.connection_frame,
            text="🟢 API Сервер",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.ACCENT_GREEN
        )
        conn_label.pack(padx=15, pady=10)
    
    def _create_header(self):
        """Верхняя панель"""
        self.header = ctk.CTkFrame(
            self,
            height=80,
            fg_color=Colors.BG_CARD,
            corner_radius=0
        )
        self.header.grid(row=0, column=1, sticky="ew")
        self.header.grid_columnconfigure(1, weight=1)
        
        # Заголовок страницы
        self.page_title = ctk.CTkLabel(
            self.header,
            text="📊 Дашборд",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.page_title.grid(row=0, column=0, padx=30, pady=20, sticky="w")
        
        # Поиск
        self.search_entry = ctk.CTkEntry(
            self.header,
            placeholder_text="🔍 Поиск событий...",
            width=300,
            height=40,
            fg_color=Colors.BG_DARK,
            border_color=Colors.TEXT_MUTED,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text_color=Colors.TEXT_MUTED
        )
        self.search_entry.grid(row=0, column=1, padx=20, pady=20, sticky="e")
        
        # Время
        self.time_label = ctk.CTkLabel(
            self.header,
            text=datetime.now().strftime("%H:%M:%S"),
            font=ctk.CTkFont(family="Consolas", size=16),
            text_color=Colors.TEXT_SECONDARY
        )
        self.time_label.grid(row=0, column=2, padx=30, pady=20, sticky="e")
    
    def _create_main_content(self):
        """Основной контент"""
        self.content = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        self.content.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
        self.content.grid_columnconfigure((0,1,2,3), weight=1)
        
        # Показываем дашборд
        self._show_dashboard()
    
    def _create_status_bar(self):
        """Статус бар"""
        self.status_bar = StatusPanel(self, height=50)
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky="ew", padx=0, pady=0)
    
    def _clear_content(self):
        """Очистка контента"""
        for widget in self.content.winfo_children():
            widget.destroy()
    
    def _show_dashboard(self):
        """Показ дашборда"""
        self._clear_content()
        self.page_title.configure(text="📊 Дашборд")
        
        # === Верхние карточки статистики ===
        stats_row = ctk.CTkFrame(self.content, fg_color="transparent")
        stats_row.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        stats_row.grid_columnconfigure((0,1,2,3), weight=1)
        
        # Общий банк
        self.total_bank_card = StatCard(
            stats_row, title="💰 ОБЩИЙ БАНК", 
            value="₽150,000", subtitle="За неделю: +25,000",
            icon="💰", glow_color=Colors.ACCENT_GREEN, trend="up",
            width=240, height=160
        )
        self.total_bank_card.grid(row=0, column=0, padx=10)
        
        # Активные вилки
        self.active_forks_card = StatCard(
            stats_row, title="🎯 АКТИВНЫЕ ВИЛКИ",
            value="12", subtitle="За час",
            icon="🎯", glow_color=Colors.ACCENT_CYAN, trend="up",
            width=240, height=160
        )
        self.active_forks_card.grid(row=0, column=1, padx=10)
        
        # Профит
        self.profit_card = StatCard(
            stats_row, title="📈 ПРОФИТ",
            value="+₽25,400", subtitle="ROI: 16.9%",
            icon="📈", glow_color=Colors.ACCENT_GREEN, trend="up",
            width=240, height=160
        )
        self.profit_card.grid(row=0, column=2, padx=10)
        
        # ROI
        self.roi_card = StatCard(
            stats_row, title="⚡ СРЕДНИЙ ROI",
            value="2.8%", subtitle="За 30 дней",
            icon="⚡", glow_color=Colors.ACCENT_YELLOW, trend="neutral",
            width=240, height=160
        )
        self.roi_card.grid(row=0, column=3, padx=10)
        
        # === Графики ===
        charts_row = ctk.CTkFrame(self.content, fg_color="transparent")
        charts_row.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        charts_row.grid_columnconfigure(0, weight=1)
        charts_row.grid_columnconfigure(1, weight=1)
        
        # График профита
        profit_chart = PremiumCard(
            charts_row, title="📈 ДИНАМИКА ПРОФИТА",
            width=500, height=250, glow_color=Colors.ACCENT_CYAN
        )
        profit_chart.grid(row=0, column=0, padx=10, sticky="nsew")
        
        # Canvas для графика
        self.profit_canvas = LiveChart(
            profit_chart.content_frame,
            width=460, height=180,
            line_color=Colors.ACCENT_GREEN
        )
        self.profit_canvas.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Распределение банка
        bank_chart = PremiumCard(
            charts_row, title="🏦 РАСПРЕДЕЛЕНИЕ БАНКА",
            width=500, height=250, glow_color=Colors.ACCENT_PURPLE
        )
        bank_chart.grid(row=0, column=1, padx=10, sticky="nsew")
        
        # Контейнер для круговой диаграммы
        self.pie_frame = ctk.CTkFrame(bank_chart.content_frame, fg_color="transparent")
        self.pie_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Просто текст вместо сложной диаграммы
        pie_data = [
            ("Marathonbet", 45000, "#00ff88"),
            ("Pinnacle", 55000, "#00d4ff"),
            ("Fonbet", 30000, "#9b59b6"),
            ("Olimp", 20000, "#ff6b35"),
        ]
        
        for name, amount, color in pie_data:
            row = ctk.CTkFrame(self.pie_frame, fg_color="transparent")
            row.pack(fill="x", pady=5)
            
            color_box = ctk.CTkFrame(row, width=20, height=20, fg_color=color, corner_radius=4)
            color_box.pack(side="left", padx=(0, 10))
            
            name_label = ctk.CTkLabel(row, text=name, font=ctk.CTkFont(size=12), text_color=Colors.TEXT_PRIMARY)
            name_label.pack(side="left")
            
            amount_label = ctk.CTkLabel(row, text=f"{amount:,} ₽", font=ctk.CTkFont(size=12, weight="bold"), text_color=color)
            amount_label.pack(side="right")
        
        # === Букмекеры ===
        bk_title = ctk.CTkLabel(
            self.content,
            text="🏦 БУКМЕКЕРЫ",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        bk_title.grid(row=2, column=0, columnspan=4, sticky="w", pady=(0, 10))
        
        self.bookmaker_cards = []
        bk_row = ctk.CTkFrame(self.content, fg_color="transparent")
        bk_row.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        bk_row.grid_columnconfigure((0,1,2,3), weight=1)
        
        bookmakers = [
            ("Marathonbet", 45000, 8000),
            ("Pinnacle", 55000, 12000),
            ("Fonbet", 30000, 3500),
            ("Olimp", 20000, 1500),
        ]
        
        for i, (name, balance, profit) in enumerate(bookmakers):
            card = BookmakerCard(bk_row, name=name, balance=balance, profit=profit, width=280, height=100)
            card.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
            self.bookmaker_cards.append(card)
        
        # === Таблица вилок ===
        forks_title = ctk.CTkLabel(
            self.content,
            text="🎯 ПОСЛЕДНИЕ ВИЛКИ",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        forks_title.grid(row=4, column=0, columnspan=4, sticky="w", pady=(0, 10))
        
        self.forks_table = ForkTable(self.content)
        self.forks_table.grid(row=5, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        self.forks_table.configure(height=300)
        self._seed_forks_table_from_cache()
    
    def _show_scanner(self):
        """Страница сканера вилок"""
        self._clear_content()
        self.page_title.configure(text="🎯 Сканер Вилок")
        
        # Фильтры
        filters_frame = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        filters_frame.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        
        # ROI фильтр
        roi_label = ctk.CTkLabel(filters_frame, text="Минимальный ROI:", text_color=Colors.TEXT_SECONDARY)
        roi_label.pack(side="left", padx=20, pady=15)
        
        roi_slider = ctk.CTkSlider(filters_frame, from_=0, to=10, number_of_steps=20, width=200)
        roi_slider.set(1.0)
        roi_slider.pack(side="left", padx=10)
        
        roi_value = ctk.CTkLabel(filters_frame, text="1.0%", text_color=Colors.ACCENT_GREEN)
        roi_value.pack(side="left", padx=10)
        
        # Время жизни
        time_label = ctk.CTkLabel(filters_frame, text="Макс. время жизни:", text_color=Colors.TEXT_SECONDARY)
        time_label.pack(side="left", padx=20)
        
        time_slider = ctk.CTkSlider(filters_frame, from_=1, to=60, number_of_steps=59, width=200)
        time_slider.set(15)
        time_slider.pack(side="left", padx=10)
        
        time_value = ctk.CTkLabel(filters_frame, text="15 мин", text_color=Colors.ACCENT_CYAN)
        time_value.pack(side="left", padx=10)
        
        # Кнопка запуска
        scan_btn = GlowingButton(
            filters_frame, 
            text="▶ ЗАПУСТИТЬ СКАНЕР",
            glow_color=Colors.ACCENT_GREEN,
            width=180,
            command=self._api_start_scanner
        )
        scan_btn.pack(side="right", padx=20, pady=10)
        
        # Таблица
        self.forks_table = ForkTable(self.content)
        self.forks_table.grid(row=1, column=0, columnspan=4, sticky="nsew", pady=(0, 20))
        self._seed_forks_table_from_cache()
    
    def _show_bookmakers(self):
        """Страница букмекеров"""
        self._clear_content()
        self.page_title.configure(text="🏦 Букмекеры")
        
        # Контент
        content_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        content_frame.grid(row=0, column=0, columnspan=4, sticky="nsew")
        
        for i in range(6):
            content_frame.grid_columnconfigure(i, weight=1)
        
        bookmakers = [
            ("Marathonbet", "🔴", 45000, 8000, Colors.ACCENT_GREEN),
            ("Pinnacle", "🔵", 55000, 12000, Colors.ACCENT_GREEN),
            ("Fonbet", "🟠", 30000, 3500, Colors.ACCENT_GREEN),
            ("Bet365", "⚪", 25000, -1500, Colors.ACCENT_RED),
            ("1xbet", "🟢", 35000, 5000, Colors.ACCENT_GREEN),
            ("Olimp", "🟡", 20000, 1500, Colors.ACCENT_GREEN),
        ]
        
        for i, (name, icon, balance, profit, color) in enumerate(bookmakers):
            card = PremiumCard(
                content_frame, title=f"{icon} {name}",
                width=240, height=180, glow_color=color
            )
            card.grid(row=0, column=i, padx=10, sticky="nsew")
            
            # Данные
            balance_lbl = ctk.CTkLabel(
                card.content_frame,
                text=f"Баланс: {balance:,} ₽",
                font=ctk.CTkFont(size=14),
                text_color=Colors.TEXT_PRIMARY
            )
            balance_lbl.pack(pady=10)
            
            profit_lbl = ctk.CTkLabel(
                card.content_frame,
                text=f"Профит: {profit:+,} ₽",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=color
            )
            profit_lbl.pack(pady=10)
            
            roi = (profit / balance) * 100 if balance > 0 else 0
            roi_lbl = ctk.CTkLabel(
                card.content_frame,
                text=f"ROI: {roi:.1f}%",
                font=ctk.CTkFont(size=12),
                text_color=Colors.TEXT_SECONDARY
            )
            roi_lbl.pack(pady=5)
    
    def _show_express(self):
        """Страница экспрессов"""
        self._clear_content()
        self.page_title.configure(text="📈 Экспрессы PRO")
        
        info = ctk.CTkLabel(
            self.content,
            text="🎯 Модуль экспрессов находится в разработке...",
            font=ctk.CTkFont(size=18),
            text_color=Colors.TEXT_SECONDARY
        )
        info.pack(pady=100)
    
    def _show_bonuses(self):
        """Страница бонусов"""
        self._clear_content()
        self.page_title.configure(text="🎁 Бонусы")
        
        info = ctk.CTkLabel(
            self.content,
            text="🎁 Система бонусов в разработке...",
            font=ctk.CTkFont(size=18),
            text_color=Colors.TEXT_SECONDARY
        )
        info.pack(pady=100)
    
    def _show_settings(self):
        """Страница настроек"""
        self._clear_content()
        self.page_title.configure(text="⚙️ Настройки")
        
        settings_frame = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        settings_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        
        # API настройки
        api_title = ctk.CTkLabel(
            settings_frame,
            text="🔗 API Настройки",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        api_title.pack(anchor="w", padx=20, pady=(20, 10))
        
        api_entry = ctk.CTkEntry(
            settings_frame,
            placeholder_text="http://localhost:5000",
            width=400,
            height=40
        )
        api_entry.insert(0, "http://localhost:5000")
        api_entry.pack(padx=20, pady=10)
        
        # Кнопка сохранения
        save_btn = GlowingButton(
            settings_frame,
            text="💾 СОХРАНИТЬ",
            glow_color=Colors.ACCENT_GREEN
        )
        save_btn.pack(pady=20)

    def _show_accounts(self):
        """Страница аккаунтов"""
        self._clear_content()
        self.page_title.configure(text="👥 Аккаунты Букмекеров")
        # В этом разделе работаем только через backend API (data/settings.db) — один источник правды.
        self.account_manager = None
        self._accounts_api_by_id = {}
        
        # Используем pack для обеих панелей рядом
        container = ctk.CTkFrame(self.content, fg_color="transparent")
        container.pack(fill="both", expand=True)
        
        # Левая панель
        left_panel = ctk.CTkFrame(container, fg_color=Colors.BG_CARD, corner_radius=12)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Заголовок
        ctk.CTkLabel(
            left_panel,
            text="📋 Мои Аккаунты",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", padx=20, pady=15)
        
        # Список аккаунтов
        accounts_scroll = ctk.CTkScrollableFrame(
            left_panel, 
            fg_color="transparent",
            height=400
        )
        accounts_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        
        # Кнопка добавления
        add_btn = GlowingButton(
            left_panel,
            text="➕ Добавить Аккаунт",
            glow_color=Colors.ACCENT_GREEN,
            width=280,
            height=45,
            command=lambda: self._show_add_account_dialog(left_panel)
        )
        add_btn.pack(pady=(0, 15))
        
        # Заполняем список аккаунтов из API
        try:
            r = requests.get(f"{self.api_base_url}/accounts", timeout=10)
            accounts = r.json().get("accounts", []) if r.status_code == 200 else []
        except Exception:
            accounts = []

        for account in accounts:
            account_id = account.get("account_id")
            if account_id:
                self._accounts_api_by_id[account_id] = account
            card = self._create_account_card(accounts_scroll, account)
            card.pack(fill="x", pady=5)

        if not accounts:
            ctk.CTkLabel(
                accounts_scroll,
                text="Нет аккаунтов. Добавьте новый.",
                text_color=Colors.TEXT_MUTED
            ).pack(pady=20)
        
        # Правая панель
        right_panel = ctk.CTkFrame(container, fg_color=Colors.BG_CARD, corner_radius=12)
        right_panel.pack(side="left", fill="both", expand=True)
        
        # Заголовок
        ctk.CTkLabel(
            right_panel,
            text="🔐 Авторизация",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", padx=20, pady=15)
        
        # Информация о выбранном аккаунте
        self.selected_account_label = ctk.CTkLabel(
            right_panel,
            text="Выберите аккаунт для авторизации",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=Colors.TEXT_SECONDARY
        )
        self.selected_account_label.pack(anchor="w", padx=20, pady=10)
        
        # Статус авторизации
        self.auth_status_frame = ctk.CTkFrame(right_panel, fg_color=Colors.BG_DARK, corner_radius=8)
        self.auth_status_frame.pack(fill="x", padx=20, pady=10)
        
        self.auth_status_label = ctk.CTkLabel(
            self.auth_status_frame,
            text="🔴 Не авторизован",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=Colors.ACCENT_RED
        )
        self.auth_status_label.pack(padx=15, pady=15)
        
        # Баланс
        self.balance_frame = ctk.CTkFrame(right_panel, fg_color=Colors.BG_DARK, corner_radius=8)
        self.balance_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            self.balance_frame,
            text="💰 Баланс:",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        self.balance_label = ctk.CTkLabel(
            self.balance_frame,
            text="—",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=Colors.ACCENT_CYAN
        )
        self.balance_label.pack(anchor="w", padx=15, pady=(0, 15))
        
        # Кнопки
        self.login_btn = GlowingButton(
            right_panel,
            text="🔐 ВОЙТИ В АККАУНТ",
            glow_color=Colors.ACCENT_GREEN,
            width=200,
            height=45,
            command=self._login_selected_account
        )
        self.login_btn.pack(pady=10)

        # Логи авторизации по выбранному аккаунту
        auth_logs_frame = ctk.CTkFrame(right_panel, fg_color=Colors.BG_DARK, corner_radius=8)
        auth_logs_frame.pack(fill="both", expand=True, padx=20, pady=10)
        ctk.CTkLabel(
            auth_logs_frame,
            text="📜 Логи авторизации:",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=15, pady=(12, 8))

        self.auth_logs_text = ctk.CTkTextbox(
            auth_logs_frame,
            height=120,
            fg_color=Colors.BG_CARD,
            text_color=Colors.TEXT_PRIMARY,
            border_color=Colors.TEXT_MUTED,
            border_width=1
        )
        self.auth_logs_text.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.auth_logs_text.insert("1.0", "Выберите аккаунт, затем нажмите вход.")
        self.auth_logs_text.configure(state="disabled")

        ctk.CTkButton(
            auth_logs_frame,
            text="🔄 Обновить логи",
            command=self._load_selected_account_auth_logs,
            width=150,
            height=34,
            fg_color=Colors.BG_CARD_HOVER,
            hover_color=Colors.BG_CARD,
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="e", padx=15, pady=(0, 12))
        
        # Поддерживаемые БК
        supported_frame = ctk.CTkFrame(right_panel, fg_color=Colors.BG_DARK, corner_radius=8)
        supported_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            supported_frame,
            text="🏦 Поддерживаемые БК:",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        bookmakers = [
            ("Marathonbet", "🟢 Работает", Colors.ACCENT_GREEN),
            ("Pinnacle", "🟢 Работает", Colors.ACCENT_GREEN),
            ("Fonbet", "🟡 В разработке", Colors.ACCENT_YELLOW),
        ]
        
        for name, status, color in bookmakers:
            row = ctk.CTkFrame(supported_frame, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=3)
            
            ctk.CTkLabel(row, text=name, font=ctk.CTkFont(family="Segoe UI", size=12), text_color=Colors.TEXT_PRIMARY).pack(side="left")
            ctk.CTkLabel(row, text=status, font=ctk.CTkFont(family="Segoe UI", size=11), text_color=color).pack(side="right")
        
        ctk.CTkLabel(supported_frame, text="", font=ctk.CTkFont(family="Segoe UI", size=10), text_color=Colors.TEXT_MUTED).pack(pady=10)
    
    def _create_account_card(self, parent, account) -> ctk.CTkFrame:
        """Создание карточки аккаунта"""
        is_api_account = isinstance(account, dict)

        # Цвета статуса
        status_colors = {
            'active': Colors.ACCENT_GREEN,
            'inactive': Colors.TEXT_MUTED,
            'error': Colors.ACCENT_RED,
            'banned': Colors.ACCENT_ORANGE
        }
        if is_api_account:
            status = 'active' if account.get('active') else 'inactive'
            bookmaker = (account.get('bookmaker') or '').lower()
            login = account.get('login') or ''
            balance = account.get('balance')
            account_id = account.get('account_id')
        else:
            status = getattr(account, "status", "inactive")
            bookmaker = getattr(account, "bookmaker", "").lower()
            login = getattr(account, "login", "")
            balance = getattr(account, "balance", None)
            account_id = getattr(account, "id", None)

        status_color = status_colors.get(status, Colors.TEXT_MUTED)
        
        # Иконки букмекеров
        bk_icons = {
            'marathon': '🏦',
            'pinnacle': '🔵',
            'fonbet': '🟠',
            'olimp': '🟡'
        }
        bk_icon = bk_icons.get(bookmaker, '🏦')
        
        card = ctk.CTkFrame(
            parent,
            fg_color=Colors.BG_CARD_HOVER,
            border_width=2,
            border_color=status_color,
            corner_radius=8
        )
        
        # Верхняя часть
        top_frame = ctk.CTkFrame(card, fg_color="transparent")
        top_frame.pack(fill="x", padx=12, pady=(10, 5))
        
        # БК иконка и название
        ctk.CTkLabel(
            top_frame,
            text=f"{bk_icon} {bookmaker.upper()}",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Статус
        ctk.CTkLabel(
            top_frame,
            text="●",
            font=ctk.CTkFont(size=14),
            text_color=status_color
        ).pack(side="right")
        
        # Логин
        ctk.CTkLabel(
            card,
            text=f"👤 {login}",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x", padx=12, pady=2)
        
        # Баланс
        if balance:
            balance_text = f"💰 {float(balance):,.0f} ₽"
            balance_color = Colors.ACCENT_GREEN
        else:
            balance_text = "💰 Не проверен"
            balance_color = Colors.TEXT_MUTED
        
        ctk.CTkLabel(
            card,
            text=balance_text,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=balance_color,
            anchor="w"
        ).pack(fill="x", padx=12, pady=(2, 10))
        
        # Сохранение ссылки на аккаунт
        card.account_id = account_id
        
        # Click handler
        def on_click(event, acc_id=account_id):
            self._select_account(acc_id)
        
        card.bind("<Button-1>", on_click)
        
        return card
    
    def _select_account(self, account_id: str):
        """Выбор аккаунта"""
        self.selected_account_id = account_id
        account = self._accounts_api_by_id.get(account_id) if hasattr(self, "_accounts_api_by_id") else None
        if not account:
            return

        bookmaker = (account.get("bookmaker") or "").upper()
        login = account.get("login") or ""
        self.selected_account_label.configure(text=f"📋 {bookmaker} - {login}")

        active = bool(account.get("active"))
        balance = account.get("balance")
        last_error = account.get("last_error")
        if active and balance is not None:
            self.auth_status_label.configure(text="Авторизован", text_color=Colors.ACCENT_GREEN)
        elif active:
            self.auth_status_label.configure(text="Активен", text_color=Colors.ACCENT_GREEN)
        elif last_error:
            self.auth_status_label.configure(text=f"Ошибка: {last_error}", text_color=Colors.ACCENT_RED)
        else:
            self.auth_status_label.configure(text="Не активен", text_color=Colors.TEXT_MUTED)

        # Баланс показываем только если ранее вернул backend `/accounts/login`
        if balance is not None:
            try:
                self.balance_label.configure(text=f"{float(balance):,.0f} ₽")
            except Exception:
                self.balance_label.configure(text="—")
        else:
            self.balance_label.configure(text="—")

        self._load_selected_account_auth_logs()
    
    def _show_add_account_dialog(self, parent):
        """Показать диалог добавления аккаунта"""
        dialog = ctk.CTkToplevel(parent)
        dialog.title("➕ Добавить Аккаунт")
        dialog.geometry("400x450")
        dialog.configure(fg_color=Colors.BG_DARK)
        dialog.grab_set()  # Модальное окно
        
        # Заголовок
        ctk.CTkLabel(
            dialog,
            text="➕ Добавить Новый Аккаунт",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(pady=20)
        
        # Букмекер
        ctk.CTkLabel(
            dialog,
            text="🏦 Букмекер:",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=40, pady=(10, 5))
        
        bk_var = ctk.StringVar(value="marathon")
        bk_combo = ctk.CTkComboBox(
            dialog,
            variable=bk_var,
            values=["marathon", "pinnacle", "fonbet"],
            width=320,
            fg_color=Colors.BG_CARD,
            button_color=Colors.ACCENT_GREEN,
            dropdown_fg_color=Colors.BG_CARD
        )
        bk_combo.pack(padx=40, pady=(0, 15))
        
        # Логин
        ctk.CTkLabel(
            dialog,
            text="👤 Логин:",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=40, pady=(10, 5))
        
        login_entry = ctk.CTkEntry(
            dialog,
            width=320,
            height=40,
            placeholder_text="Введите логин",
            fg_color=Colors.BG_CARD,
            border_color=Colors.TEXT_MUTED
        )
        login_entry.pack(padx=40, pady=(0, 15))
        
        # Пароль
        ctk.CTkLabel(
            dialog,
            text="🔑 Пароль:",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=40, pady=(10, 5))
        
        password_entry = ctk.CTkEntry(
            dialog,
            width=320,
            height=40,
            placeholder_text="Введите пароль",
            show="●",
            fg_color=Colors.BG_CARD,
            border_color=Colors.TEXT_MUTED
        )
        password_entry.pack(padx=40, pady=(0, 15))
        
        # Прокси
        ctk.CTkLabel(
            dialog,
            text="🌐 Прокси (опционально):",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=40, pady=(10, 5))
        
        proxy_entry = ctk.CTkEntry(
            dialog,
            width=320,
            height=40,
            placeholder_text="http://user:pass@host:port",
            fg_color=Colors.BG_CARD,
            border_color=Colors.TEXT_MUTED
        )
        proxy_entry.pack(padx=40, pady=(0, 20))
        
        # Кнопки
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        def save_account():
            bk = bk_var.get()
            login = login_entry.get()
            password = password_entry.get()
            proxy = proxy_entry.get() if proxy_entry.get() else None
            
            if login and password:
                try:
                    account_id = f"{bk}_{login}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    payload = {
                        "account_id": account_id,
                        "bookmaker": bk,
                        "login": login,
                        "password": password,
                    }
                    if proxy:
                        payload["proxy"] = proxy

                    requests.post(f"{self.api_base_url}/accounts/add", json=payload, timeout=10)
                    dialog.destroy()
                    self._refresh_accounts_list()
                except Exception:
                    self._show_toast("Ошибка сохранения аккаунта", is_error=True)
            else:
                # Показать ошибку
                pass
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Сохранить",
            command=save_account,
            width=130,
            height=40,
            fg_color=Colors.ACCENT_GREEN,
            hover_color="#00cc6a",
            text_color=Colors.BG_DARK,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            btn_frame,
            text="❌ Отмена",
            command=dialog.destroy,
            width=130,
            height=40,
            fg_color=Colors.TEXT_MUTED,
            hover_color=Colors.ACCENT_RED,
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left", padx=10)
    
    def _refresh_accounts_list(self):
        """Обновление списка аккаунтов"""
        if hasattr(self, '_show_accounts'):
            self._show_accounts()
    
    def _login_selected_account(self):
        """Вход в выбранный аккаунт"""
        if not hasattr(self, 'selected_account_id') or not self.selected_account_id:
            self._show_toast("⚠️ Выберите аккаунт", is_error=True)
            return

        self._show_toast("Выполняется вход...", is_error=False)

        def _task():
            resp = {"success": False, "message": "Ошибка запроса"}
            try:
                r = requests.post(
                    f"{self.api_base_url}/accounts/login",
                    json={"account_id": self.selected_account_id},
                    timeout=120,
                )
                resp = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
            except Exception as e:
                resp = {"success": False, "message": str(e)}

            self.after(0, lambda: self._on_login_complete(resp))

        threading.Thread(target=_task, daemon=True).start()
    
    def _on_login_complete(self, result):
        """Обработка результата входа"""
        if isinstance(result, dict):
            success = bool(result.get("success"))
            message = result.get("message") or ""
            balance = result.get("balance")
            account_id = result.get("account_id") or getattr(self, "selected_account_id", None)
        else:
            success = bool(getattr(result, "success", False))
            message = getattr(result, "message", "") or ""
            balance = getattr(result, "balance", None)
            account_id = getattr(result, "account_id", None) or getattr(self, "selected_account_id", None)

        if success:
            self._show_toast(f"Вход выполнен! Баланс: {balance}")
            self.auth_status_label.configure(
                text="Авторизован",
                text_color=Colors.ACCENT_GREEN
            )
            if balance is not None:
                try:
                    self.balance_label.configure(text=f"{float(balance):,.0f} ₽")
                except Exception:
                    self.balance_label.configure(text="—")
        else:
            self._show_toast(f"Ошибка: {message}", is_error=True)
            self.auth_status_label.configure(
                text="Ошибка",
                text_color=Colors.ACCENT_RED
            )

        # Обновляем выбранный аккаунт в кеше, чтобы карточка справа не “моргала” рефетчем.
        if account_id and isinstance(result, dict):
            if hasattr(self, "_accounts_api_by_id") and account_id in self._accounts_api_by_id:
                self._accounts_api_by_id[account_id]["balance"] = balance
                self._accounts_api_by_id[account_id]["active"] = bool(success)
                self._accounts_api_by_id[account_id]["last_error"] = None if success else (message or "login_failed")
            self._select_account(account_id)

    def _load_selected_account_auth_logs(self):
        """Подгружает логи авторизации выбранного аккаунта."""
        if not hasattr(self, "auth_logs_text"):
            return
        account_id = getattr(self, "selected_account_id", None)
        if not account_id:
            self._set_auth_logs_text("Выберите аккаунт для просмотра логов.")
            return

        def _task():
            text = "Логи недоступны"
            try:
                r = requests.get(
                    f"{self.api_base_url}/accounts/auth-logs",
                    params={"account_id": account_id, "limit": 30},
                    timeout=10,
                )
                data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
                logs = data.get("logs", []) if isinstance(data, dict) else []
                if logs:
                    lines = []
                    for item in logs:
                        ts = item.get("created_at", "")
                        level = str(item.get("level", "")).upper()
                        msg = item.get("message", "")
                        lines.append(f"[{ts}] {level}: {msg}")
                    text = "\n".join(lines)
                else:
                    text = "Логи пока пустые."
            except Exception as e:
                text = f"Ошибка загрузки логов: {e}"

            self.after(0, lambda: self._set_auth_logs_text(text))

        threading.Thread(target=_task, daemon=True).start()

    def _set_auth_logs_text(self, text: str):
        """Безопасно обновляет текстовое поле логов."""
        if not hasattr(self, "auth_logs_text"):
            return
        self.auth_logs_text.configure(state="normal")
        self.auth_logs_text.delete("1.0", "end")
        self.auth_logs_text.insert("1.0", text)
        self.auth_logs_text.configure(state="disabled")
    
    def _check_balance_selected(self):
        """Проверка баланса"""
        self._show_toast("💰 Проверка баланса...")
        
        # Заглушка
        import random
        balance = random.uniform(10000, 100000)
        self.balance_label.configure(text=f"{balance:,.0f} ₽")
    
    def _show_toast(self, message: str, is_error: bool = False):
        """Показать всплывающее уведомление"""
        color = Colors.ACCENT_RED if is_error else Colors.ACCENT_GREEN
        
        toast = ctk.CTkToplevel(self)
        toast.geometry("300x80")
        toast.configure(fg_color=Colors.BG_CARD)
        toast.overrideredirect(True)
        
        # Позиция
        toast.geometry(f"+{self.winfo_x() + 600}+{self.winfo_y() + 500}")
        
        frame = ctk.CTkFrame(
            toast,
            fg_color=Colors.BG_CARD,
            border_width=2,
            border_color=color,
            corner_radius=8
        )
        frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        ctk.CTkLabel(
            frame,
            text=message,
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=Colors.TEXT_PRIMARY
        ).pack(pady=20)
        
        # Автозакрытие
        toast.after(3000, toast.destroy)
    
    # ========== Backend integration ==========
    def _start_api_integration(self):
        """Запускает загрузку данных, polling и (если доступно) Socket.IO клиент."""
        threading.Thread(target=self._load_initial_forks_from_api, daemon=True).start()
        threading.Thread(target=self._status_poller_loop, daemon=True).start()

        if socketio is not None:
            threading.Thread(target=self._start_socketio_client, daemon=True).start()
        else:
            # UI не критичен: будет идти HTTP-подгрузка.
            pass

    def _seed_forks_table_from_cache(self):
        """Перерисовывает `ForkTable` из текущего кеша."""
        if not hasattr(self, "forks_table") or not self.forks_table:
            return

        if not self._forks_cache_raw:
            return

        # Сбрасываем внутренний список и удаляем виджеты строк
        try:
            self.forks_table.forks = []
            for widget in self.forks_table.rows_frame.winfo_children():
                widget.destroy()
        except Exception:
            pass

        # Добавляем от старых к новым, чтобы вверху были самые свежие
        try:
            for fork_dict in reversed(self._forks_cache_raw[: self.forks_table.max_display]):
                self.forks_table.add_fork(map_fork_api_to_ui(fork_dict))
        except Exception:
            pass

    def _handle_new_fork(self, fork_dict: Dict):
        """Обрабатывает событие `new_fork` (из Socket.IO)."""
        if not isinstance(fork_dict, dict):
            return

        fork_id = fork_dict.get("id")

        def _update_ui():
            # Дедупликация
            if fork_id is not None:
                if any(f.get("id") == fork_id for f in self._forks_cache_raw):
                    return

            self._forks_cache_raw.insert(0, fork_dict)
            self._forks_cache_raw = self._forks_cache_raw[:100]
            self._forks_seen = len(self._forks_cache_raw)

            if hasattr(self, "forks_table") and self.forks_table and self.forks_table.winfo_exists():
                try:
                    self.forks_table.add_fork(map_fork_api_to_ui(fork_dict))
                except Exception:
                    pass

            # Быстро обновляем счётчик вилок на дашборде (если он видим)
            if hasattr(self, "active_forks_card"):
                try:
                    self.active_forks_card.update_value(str(self._forks_seen))
                except Exception:
                    pass

        self.after(0, _update_ui)

    def _start_socketio_client(self):
        """Подключает socket.io клиент и подписывается на `new_fork`."""
        if socketio is None:
            return

        try:
            self._socket_client = socketio.Client(logger=False, engineio_logger=False, reconnection=True)

            @self._socket_client.event
            def connect():
                self.after(0, lambda: None)

            @self._socket_client.on("new_fork")
            def on_new_fork(data):
                self._handle_new_fork(data)

            self._socket_client.connect(self.socket_url, transports=["websocket"], wait_timeout=5)
            self._socket_client.wait()
        except Exception:
            # Если websocket недоступен — всё равно работает HTTP-подгрузка.
            self._socket_client = None

    def _load_initial_forks_from_api(self):
        """Грузит последние вилки через HTTP и подготавливает UI."""
        try:
            r = requests.get(f"{self.api_base_url}/forks", timeout=10)
            forks = r.json().get("forks", [])
        except Exception:
            forks = []

        def _apply():
            self._forks_cache_raw = forks[:100]
            self._forks_seen = len(self._forks_cache_raw)
            self._seed_forks_table_from_cache()

        self.after(0, _apply)

    def _apply_status_to_cards(self, stats: Dict):
        """Обновляет верхние карточки статистики (по возможности)."""
        try:
            if hasattr(self, "active_forks_card"):
                self.active_forks_card.update_value(str(stats.get("forks_found", self._forks_seen)))

            if hasattr(self, "profit_card"):
                profit = stats.get("profit", 0.0) or 0.0
                self.profit_card.update_value(f"+\u20bd{float(profit):,.0f}")
        except Exception:
            pass

    def _status_poller_loop(self):
        """Периодически обновляет карточки из `GET /api/status`."""
        while not self._api_stop_event.is_set():
            try:
                r = requests.get(f"{self.api_base_url}/status", timeout=5)
                if r.status_code == 200:
                    payload = r.json()
                    stats = payload.get("stats", {}) if isinstance(payload, dict) else {}
                    self.after(0, lambda s=stats: self._apply_status_to_cards(s))
            except Exception:
                pass

            time.sleep(5)

    def _api_start_scanner(self):
        """Нажатие кнопки `ЗАПУСТИТЬ СКАНЕР`. Запускает backend-сканер."""
        # Сбрасываем локальные данные UI до получения новых событий
        self._forks_cache_raw = []
        self._forks_seen = 0
        try:
            if hasattr(self, "forks_table") and self.forks_table and self.forks_table.winfo_exists():
                self.forks_table.forks = []
                for widget in self.forks_table.rows_frame.winfo_children():
                    widget.destroy()
        except Exception:
            pass

        def _task():
            try:
                requests.post(f"{self.api_base_url}/start", json={}, timeout=10)
                self.after(0, lambda: self._seed_forks_table_from_cache())
            except Exception:
                self.after(0, lambda: self._show_toast("Ошибка запуска сканера", is_error=True))

        threading.Thread(target=_task, daemon=True).start()

    def _api_stop_scanner(self):
        """Остановка backend-сканера (на случай добавления UI-кнопки)."""
        def _task():
            try:
                requests.post(f"{self.api_base_url}/stop", json={}, timeout=10)
            except Exception:
                pass

        threading.Thread(target=_task, daemon=True).start()

    def _start_demo(self):
        """Запуск демо данных - упрощённая версия"""
        self.demo_running = True
        
        def demo_loop():
            while self.demo_running:
                time.sleep(5)
                try:
                    # Обновление времени
                    self.after(0, lambda: self._update_time_display())
                except:
                    pass
        
        thread = threading.Thread(target=demo_loop, daemon=True)
        thread.start()
    
    def _update_time_display(self):
        """Обновление времени"""
        try:
            if hasattr(self, 'time_label') and self.time_label.winfo_exists():
                self.time_label.configure(text=datetime.now().strftime("%H:%M:%S"))
            if hasattr(self, 'status_bar') and self.status_bar.winfo_exists():
                self.status_bar.update_time()
        except:
            pass
    
    def stop_demo(self):
        """Остановка демо"""
        self.demo_running = False


def main():
    """Запуск приложения"""
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
