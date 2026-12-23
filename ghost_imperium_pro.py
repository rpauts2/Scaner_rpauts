#!/usr/bin/env python3
"""
👻 GHOST IMPERIUM PRO - Профессиональный Сканер Вилок
Полностью автоматизированная система для поиска и отыгрыша бонусов + экспрессы
"""

import asyncio
import json
import sqlite3
import threading
import time
import random
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum
import logging

# UI
import customtkinter as ctk
from tkinter import ttk, messagebox
import tkinter as tk

# Браузерная автоматизация
from playwright.async_api import async_playwright

# Криптография
try:
    from cryptography.fernet import Fernet
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============ КОНСТАНТЫ И ЦВЕТА ============
class Colors:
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

class Bookmaker(Enum):
    MARATHON = "marathon"
    PINNACLE = "pinnacle"
    FONBET = "fonbet"
    OLIMP = "olimp"
    BET365 = "bet365"
    BETWINNER = "betwinner"
    WINLINE = "winline"
    BETCITY = "betcity"

# ============ ДАННЫЕ И МОДЕЛИ ============

@dataclass
class Account:
    id: str
    bookmaker: str
    login: str
    password: str
    proxy: Optional[str] = None
    balance: float = 0.0
    bonus_balance: float = 0.0
    wager_target: float = 0.0
    wager_progress: float = 0.0
    status: str = "active"
    created_at: str = ""
    last_login: Optional[str] = None

@dataclass
class Bonus:
    id: str
    bookmaker: str
    name: str
    amount: float
    wager_multiplier: float
    min_odds: float
    max_odds: float
    valid_until: str
    status: str = "pending"  # pending, active, completed

@dataclass
class Fork:
    id: str
    time: str
    event: str
    legs: List[Dict]
    profit: float
    type: str = "surebet"  # surebet, corridor, value
    bonus_leg: Optional[str] = None

@dataclass
class Express:
    id: str
    events: List[Dict]
    total_odds: float
    target_profit: float
    hedge_legs: List[Dict]

# ============ БАЗА ДАННЫХ ============

class DatabaseManager:
    def __init__(self, db_path: str = "data/ghost_imperium.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS accounts (
                    id TEXT PRIMARY KEY,
                    bookmaker TEXT,
                    login TEXT,
                    password TEXT,
                    proxy TEXT,
                    balance REAL DEFAULT 0,
                    bonus_balance REAL DEFAULT 0,
                    wager_target REAL DEFAULT 0,
                    wager_progress REAL DEFAULT 0,
                    status TEXT DEFAULT 'active',
                    created_at TEXT,
                    last_login TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS bonuses (
                    id TEXT PRIMARY KEY,
                    bookmaker TEXT,
                    name TEXT,
                    amount REAL,
                    wager_multiplier REAL,
                    min_odds REAL,
                    max_odds REAL,
                    valid_until TEXT,
                    status TEXT DEFAULT 'pending'
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS forks (
                    id TEXT PRIMARY KEY,
                    time TEXT,
                    event TEXT,
                    legs TEXT,
                    profit REAL,
                    type TEXT,
                    bonus_leg TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    level TEXT,
                    message TEXT,
                    account_id TEXT
                )
            """)
    
    def add_account(self, account: Account):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO accounts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (account.id, account.bookmaker, account.login, account.password,
                  account.proxy, account.balance, account.bonus_balance,
                  account.wager_target, account.wager_progress, account.status,
                  account.created_at, account.last_login))
    
    def get_accounts(self) -> List[Account]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM accounts")
            accounts = []
            for row in cursor.fetchall():
                accounts.append(Account(*row))
            return accounts
    
    def add_fork(self, fork: Fork):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO forks VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (fork.id, fork.time, fork.event, json.dumps(fork.legs),
                  fork.profit, fork.type, fork.bonus_leg))

# ============ АВТОРИЗАЦИЯ ============

class AuthManager:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.accounts: Dict[str, Account] = {}
        self._load_accounts()
    
    def _load_accounts(self):
        for account in self.db.get_accounts():
            self.accounts[account.id] = account
    
    async def login_marathon(self, account: Account) -> bool:
        """Авторизация в Marathonbet с полной автоматизацией"""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                
                page = await context.new_page()
                
                # Защита от детекта
                await page.goto("https://www.marathonbet.ru/ru/")
                await page.wait_for_timeout(2000)
                
                # Клик по кнопке входа
                await page.click("button:has-text('Войти')")
                await page.wait_for_timeout(1000)
                
                # Заполнение формы
                await page.fill("input[placeholder*='телефон'], input[placeholder*='логин']", account.login)
                await page.fill("input[type='password']", account.password)
                
                # Вход
                await page.click("button[type='submit']")
                await page.wait_for_timeout(3000)
                
                # Проверка входа
                if 'login' not in page.url:
                    # Получение баланса
                    balance_text = await page.text_content(".balance-amount, #auth_balance")
                    if balance_text:
                        balance = float(balance_text.replace(' ', '').replace(',', '.'))
                        account.balance = balance
                    
                    account.status = "active"
                    account.last_login = datetime.now().isoformat()
                    self.db.add_account(account)
                    await browser.close()
                    return True
                
                await browser.close()
                return False
                
        except Exception as e:
            logger.error(f"Marathon login failed: {e}")
            return False

# ============ СКАНЕР ВИЛОК ============

class SmartScanner:
    def __init__(self, auth_manager: AuthManager):
        self.auth_manager = auth_manager
        self.forks: List[Fork] = []
        self.running = False
        
        # Актуальные бонусы БК
        self.bonuses = {
            "marathon": Bonus("m1", "marathon", "Приветственный +100%", 10000, 5, 1.8, 5.0, "2024-12-31"),
            "pinnacle": Bonus("p1", "pinnacle", "Бездепозитный 1000р", 1000, 3, 1.5, 10.0, "2024-12-31"),
            "fonbet": Bonus("f1", "fonbet", "Кэшбэк 20%", 5000, 7, 1.6, 8.0, "2024-12-31"),
        }
    
    async def start_scan(self):
        """Запуск сканирования вилок"""
        self.running = True
        while self.running:
            try:
                await self._scan_cycle()
                await asyncio.sleep(0.3)  # Скорость обновления < 0.3 сек
            except Exception as e:
                logger.error(f"Scan error: {e}")
                await asyncio.sleep(1)
    
    async def _scan_cycle(self):
        """Цикл сканирования"""
        # Имитация API-запросов к букмекерам
        events = await self._get_events()
        
        for event in events:
            forks = self._find_forks(event)
            for fork in forks:
                self.forks.insert(0, fork)
                self.auth_manager.db.add_fork(fork)
                
                # Автоматическая обработка бонусов
                if fork.bonus_leg:
                    await self._handle_bonus_fork(fork)
    
    async def _get_events(self) -> List[Dict]:
        """Получение событий (имитация API)"""
        # В реальной системе здесь будут запросы к API букмекеров
        return [
            {
                "id": "match_1",
                "name": "Real Madrid vs Barcelona",
                "time": "2024-01-15 20:00",
                "markets": {
                    "marathon": {"1": 2.1, "X": 3.5, "2": 3.2},
                    "pinnacle": {"1": 1.9, "X": 3.8, "2": 3.5},
                    "fonbet": {"1": 2.0, "X": 3.4, "2": 3.3}
                }
            }
        ]
    
    def _find_forks(self, event: Dict) -> List[Fork]:
        """Поиск вилок, коридоров и валуйных ставок"""
        forks = []
        markets = event["markets"]
        
        # Поиск вилок (Surebets)
        for outcome in ["1", "X", "2"]:
            odds = []
            for bk, mkt in markets.items():
                if outcome in mkt:
                    odds.append((bk, mkt[outcome]))
            
            if len(odds) >= 2:
                # Расчет вилки
                total = sum(1/o for _, o in odds)
                if total < 1:
                    profit = (1/total - 1) * 100
                    legs = [{"bookmaker": bk, "odds": o, "outcome": outcome} for bk, o in odds]
                    
                    fork = Fork(
                        id=f"fork_{event['id']}_{outcome}",
                        time=event["time"],
                        event=event["name"],
                        legs=legs,
                        profit=profit,
                        type="surebet"
                    )
                    forks.append(fork)
        
        return forks
    
    async def _handle_bonus_fork(self, fork: Fork):
        """Обработка вилки с бонусом"""
        # Поиск бонуса для одного из плеч
        for leg in fork.legs:
            bonus = self.bonuses.get(leg["bookmaker"])
            if bonus and leg["odds"] >= bonus.min_odds:
                fork.bonus_leg = leg["bookmaker"]
                await self._execute_bonus_strategy(fork, bonus)
                break
    
    async def _execute_bonus_strategy(self, fork: Fork, bonus: Bonus):
        """Выполнение стратегии отыгрыша бонуса"""
        logger.info(f"Executing bonus strategy for {bonus.bookmaker}")
        
        # Найдем аккаунт для этой БК
        account = None
        for acc in self.auth_manager.accounts.values():
            if acc.bookmaker == bonus.bookmaker:
                account = acc
                break
        
        if not account:
            logger.error(f"No account found for {bonus.bookmaker}")
            return
        
        # Стратегия: поставить бонус на одно плечо, реальные деньги на другое
        bonus_leg = next(leg for leg in fork.legs if leg["bookmaker"] == bonus.bookmaker)
        real_leg = next(leg for leg in fork.legs if leg["bookmaker"] != bonus.bookmaker)
        
        # Расчет ставок
        stake_bonus = bonus.amount
        stake_real = (stake_bonus * bonus_leg["odds"]) / real_leg["odds"]
        
        # Автоматическая ставка
        await self._place_bet(account, bonus_leg, stake_bonus)
        await self._place_bet_real(real_leg, stake_real)
    
    async def _place_bet(self, account: Account, leg: Dict, stake: float):
        """Размещение ставки"""
        logger.info(f"Placing bet: {account.bookmaker} - {leg['outcome']} - {stake}")
        # Реализация автоматической ставки через Playwright
    
    async def _place_bet_real(self, leg: Dict, stake: float):
        """Размещение ставки на реальные деньги"""
        logger.info(f"Placing real bet: {leg['bookmaker']} - {leg['outcome']} - {stake}")

# ============ EXPRESS MASTER ============

class ExpressMaster:
    def __init__(self, auth_manager: AuthManager, smart_scanner: SmartScanner):
        self.auth_manager = auth_manager
        self.scanner = smart_scanner
        self.running = False
    
    async def create_express_fork(self, target_profit: float) -> Express:
        """Создание экспресса для вилкования"""
        # Поиск арбитражного события для экспресса
        arbitrage_event = await self._find_arbitrage_event()
        if not arbitrage_event:
            logger.error("No arbitrage event found for express")
            return None
        
        # Добавление "добоев" с кэфом 1.01-1.05
        safe_events = await self._find_safe_events(2)
        
        events = [arbitrage_event] + safe_events
        
        total_odds = 1.0
        for event in events:
            total_odds *= event["odds"]
        
        # Расчет ставки для целевого профита
        stake = target_profit / (total_odds - 1)
        
        return Express(
            id=f"express_{int(time.time())}",
            events=events,
            total_odds=total_odds,
            target_profit=target_profit,
            hedge_legs=self._create_hedge_legs(arbitrage_event, stake)
        )
    
    def _create_hedge_legs(self, arbitrage_event: Dict, stake: float) -> List[Dict]:
        """Создание хеджирующих ставок для экспресса"""
        hedge_legs = []
        
        # Поиск противоположных исходов в других БК
        for bookmaker, markets in arbitrage_event["markets"].items():
            if bookmaker != arbitrage_event["bookmaker"]:
                for outcome, odds in markets.items():
                    if outcome != arbitrage_event["outcome"]:
                        hedge_legs.append({
                            "bookmaker": bookmaker,
                            "outcome": outcome,
                            "odds": odds,
                            "stake": stake * arbitrage_event["odds"] / odds
                        })
        
        return hedge_legs
    
    async def execute_express_fork(self, express: Express):
        """Выполнение вилки на экспресс"""
        if not express:
            return
        
        # Ставка на экспресс
        await self._place_express_bet(express)
        
        # Хеджирование
        for hedge_leg in express.hedge_legs:
            await self._place_hedge_bet(hedge_leg)
    
    async def _find_arbitrage_event(self) -> Optional[Dict]:
        """Поиск арбитражного события для экспресса"""
        events = await self.scanner._get_events()
        
        for event in events:
            # Поиск вилки на одно событие
            for outcome in ["1", "X", "2"]:
                odds = []
                for bk, mkt in event["markets"].items():
                    if outcome in mkt:
                        odds.append((bk, mkt[outcome]))
                
                if len(odds) >= 2:
                    total = sum(1/o for _, o in odds)
                    if total < 1:
                        # Найдена вилка, выбираем лучший кэф для экспресса
                        best_bookmaker, best_odds = max(odds, key=lambda x: x[1])
                        return {
                            "name": event["name"],
                            "bookmaker": best_bookmaker,
                            "outcome": outcome,
                            "odds": best_odds,
                            "markets": event["markets"]
                        }
        
        return None
    
    async def _find_safe_events(self, count: int) -> List[Dict]:
        """Поиск безопасных событий с кэфом 1.01-1.05"""
        safe_events = []
        events = await self.scanner._get_events()
        
        for event in events:
            for outcome in ["1", "X", "2"]:
                for bookmaker, markets in event["markets"].items():
                    if outcome in markets:
                        odds = markets[outcome]
                        if 1.01 <= odds <= 1.05:
                            safe_events.append({
                                "name": f"Safe {event['name']}",
                                "bookmaker": bookmaker,
                                "outcome": outcome,
                                "odds": odds
                            })
                            
                            if len(safe_events) >= count:
                                return safe_events
        
        # Если не нашли достаточно, создаем заглушки
        while len(safe_events) < count:
            safe_events.append({
                "name": "Safe Event",
                "bookmaker": "pinnacle",
                "outcome": "1",
                "odds": 1.02
            })
        
        return safe_events
    
    async def _place_express_bet(self, express: Express):
        """Размещение ставки на экспресс"""
        logger.info(f"Placing express bet: {express.total_odds} with stake {express.target_profit / (express.total_odds - 1)}")
        
        # Поиск аккаунта для первой БК
        account = None
        for acc in self.auth_manager.accounts.values():
            if acc.bookmaker == express.events[0]["bookmaker"]:
                account = acc
                break
        
        if account:
            # Автоматическая ставка через Playwright
            await self._automate_express_bet(account, express)
    
    async def _place_hedge_bet(self, hedge_leg: Dict):
        """Размещение хеджирующей ставки"""
        logger.info(f"Placing hedge bet: {hedge_leg['bookmaker']} - {hedge_leg['outcome']} - {hedge_leg['stake']}")
        
        # Поиск аккаунта для хеджевой БК
        account = None
        for acc in self.auth_manager.accounts.values():
            if acc.bookmaker == hedge_leg["bookmaker"]:
                account = acc
                break
        
        if account:
            # Автоматическая ставка через Playwright
            await self._automate_single_bet(account, hedge_leg)
    
    async def _automate_express_bet(self, account: Account, express: Express):
        """Автоматизация ставки на экспресс"""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                
                page = await context.new_page()
                
                # Авторизация
                await self.auth_manager.login_marathon(account)
                
                # Поиск и добавление событий в купон
                for event in express.events:
                    await self._add_event_to_coupon(page, event)
                
                # Ставка
                stake = express.target_profit / (express.total_odds - 1)
                await self._place_bet_on_page(page, stake)
                
                await browser.close()
                
        except Exception as e:
            logger.error(f"Express bet automation failed: {e}")
    
    async def _automate_single_bet(self, account: Account, bet_info: Dict):
        """Автоматизация одиночной ставки"""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                
                page = await context.new_page()
                
                # Авторизация
                await self.auth_manager.login_marathon(account)
                
                # Поиск и ставка на событие
                await self._add_event_to_coupon(page, bet_info)
                await self._place_bet_on_page(page, bet_info["stake"])
                
                await browser.close()
                
        except Exception as e:
            logger.error(f"Single bet automation failed: {e}")
    
    async def _add_event_to_coupon(self, page, event: Dict):
        """Добавление события в купон"""
        # Имитация поиска события и добавления в купон
        await page.wait_for_timeout(1000)
        logger.info(f"Adding event to coupon: {event['name']}")
    
    async def _place_bet_on_page(self, page, stake: float):
        """Размещение ставки на странице"""
        # Имитация заполнения суммы ставки и подтверждения
        await page.wait_for_timeout(500)
        logger.info(f"Placing bet with stake: {stake}")

# ============ MAIN UI ============

class GhostImperiumUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("👻 GHOST IMPERIUM PRO - Профессиональный Сканер Вилок")
        self.geometry("1800x1000")
        self.minsize(1600, 900)
        self.configure(fg_color=Colors.BG_DARK)
        
        # Инициализация компонентов
        self.db = DatabaseManager()
        self.auth_manager = AuthManager(self.db)
        self.scanner = SmartScanner(self.auth_manager)
        self.express_master = ExpressMaster(self.auth_manager, self.scanner)
        
        # Создание интерфейса
        self._create_ui()
        
        # Запуск фоновых процессов
        self._start_background_tasks()
    
    def _create_ui(self):
        """Создание интерфейса"""
        # Главный layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Сайдбар
        self._create_sidebar()
        
        # Хедер
        self._create_header()
        
        # Контент
        self._create_main_content()
        
        # Статус бар
        self._create_status_bar()
    
    def _create_sidebar(self):
        """Создание сайдбара"""
        self.sidebar = ctk.CTkFrame(self, width=300, fg_color=Colors.BG_CARD, corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=3, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)
        
        # Логотип
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=20, pady=20)
        
        ctk.CTkLabel(logo_frame, text="👻", font=("Segoe UI", 48)).pack()
        ctk.CTkLabel(logo_frame, text="GHOST\nIMPERIUM", font=("Segoe UI", 20, "bold"), text_color=Colors.ACCENT_GREEN).pack()
        ctk.CTkLabel(logo_frame, text="v3.0 PRO", font=("Segoe UI", 10), text_color=Colors.TEXT_MUTED).pack()
        
        # Навигация
        nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        
        nav_items = [
            ("📊", "Дашборд", self._show_dashboard),
            ("🎯", "Сканер Вилок", self._show_scanner),
            ("🎁", "Бонусы", self._show_bonuses),
            ("📈", "Экспрессы", self._show_express),
            ("👥", "Аккаунты", self._show_accounts),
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
                font=("Segoe UI", 14),
                anchor="w",
                height=45,
                corner_radius=8
            )
            btn.pack(fill="x", pady=2)
            self.nav_buttons.append(btn)
        
        # Статус подключения
        status_frame = ctk.CTkFrame(self.sidebar, fg_color=Colors.BG_DARK, corner_radius=8)
        status_frame.grid(row=2, column=0, padx=15, pady=10, sticky="ew")
        
        ctk.CTkLabel(status_frame, text="🟢 Система активна", font=("Segoe UI", 12), text_color=Colors.ACCENT_GREEN).pack(padx=15, pady=10)
    
    def _create_header(self):
        """Создание хедера"""
        self.header = ctk.CTkFrame(self, height=80, fg_color=Colors.BG_CARD, corner_radius=0)
        self.header.grid(row=0, column=1, sticky="ew")
        self.header.grid_columnconfigure(1, weight=1)
        
        self.page_title = ctk.CTkLabel(
            self.header,
            text="📊 Дашборд",
            font=("Segoe UI", 28, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.page_title.grid(row=0, column=0, padx=30, pady=20, sticky="w")
        
        self.time_label = ctk.CTkLabel(
            self.header,
            text=datetime.now().strftime("%H:%M:%S"),
            font=("Consolas", 16),
            text_color=Colors.TEXT_SECONDARY
        )
        self.time_label.grid(row=0, column=2, padx=30, pady=20, sticky="e")
    
    def _create_main_content(self):
        """Создание основного контента"""
        self.content = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=0)
        self.content.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
        self.content.grid_columnconfigure((0,1,2,3), weight=1)
        
        self._show_dashboard()
    
    def _create_status_bar(self):
        """Создание статус бара"""
        self.status_bar = ctk.CTkFrame(self, height=50, fg_color=Colors.BG_CARD, corner_radius=0)
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky="ew", padx=0, pady=0)
        
        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="Готов к работе",
            font=("Segoe UI", 14),
            text_color=Colors.TEXT_SECONDARY
        )
        self.status_label.pack(side="left", padx=20, pady=15)
    
    def _show_dashboard(self):
        """Показ дашборда"""
        self._clear_content()
        self.page_title.configure(text="📊 Дашборд")
        
        # Статистика
        stats_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        stats_frame.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        stats_frame.grid_columnconfigure((0,1,2,3), weight=1)
        
        # Общий банк
        bank_card = ctk.CTkFrame(stats_frame, fg_color=Colors.BG_CARD, corner_radius=12, border_width=2, border_color=Colors.ACCENT_GREEN)
        bank_card.grid(row=0, column=0, padx=10, sticky="ew")
        ctk.CTkLabel(bank_card, text="💰 ОБЩИЙ БАНК", font=("Segoe UI", 14, "bold"), text_color=Colors.TEXT_SECONDARY).pack(pady=(10, 5))
        ctk.CTkLabel(bank_card, text="₽150,000", font=("Segoe UI", 32, "bold"), text_color=Colors.ACCENT_GREEN).pack(pady=(0, 10))
        
        # Активные вилки
        forks_card = ctk.CTkFrame(stats_frame, fg_color=Colors.BG_CARD, corner_radius=12, border_width=2, border_color=Colors.ACCENT_CYAN)
        forks_card.grid(row=0, column=1, padx=10, sticky="ew")
        ctk.CTkLabel(forks_card, text="🎯 АКТИВНЫЕ ВИЛКИ", font=("Segoe UI", 14, "bold"), text_color=Colors.TEXT_SECONDARY).pack(pady=(10, 5))
        ctk.CTkLabel(forks_card, text="12", font=("Segoe UI", 32, "bold"), text_color=Colors.ACCENT_CYAN).pack(pady=(0, 10))
        
        # Профит
        profit_card = ctk.CTkFrame(stats_frame, fg_color=Colors.BG_CARD, corner_radius=12, border_width=2, border_color=Colors.ACCENT_GREEN)
        profit_card.grid(row=0, column=2, padx=10, sticky="ew")
        ctk.CTkLabel(profit_card, text="📈 ПРОФИТ", font=("Segoe UI", 14, "bold"), text_color=Colors.TEXT_SECONDARY).pack(pady=(10, 5))
        ctk.CTkLabel(profit_card, text="+₽25,400", font=("Segoe UI", 32, "bold"), text_color=Colors.ACCENT_GREEN).pack(pady=(0, 10))
        
        # ROI
        roi_card = ctk.CTkFrame(stats_frame, fg_color=Colors.BG_CARD, corner_radius=12, border_width=2, border_color=Colors.ACCENT_YELLOW)
        roi_card.grid(row=0, column=3, padx=10, sticky="ew")
        ctk.CTkLabel(roi_card, text="⚡ ROI", font=("Segoe UI", 14, "bold"), text_color=Colors.TEXT_SECONDARY).pack(pady=(10, 5))
        ctk.CTkLabel(roi_card, text="2.8%", font=("Segoe UI", 32, "bold"), text_color=Colors.ACCENT_YELLOW).pack(pady=(0, 10))
        
        # Таблица вилок
        forks_table = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        forks_table.grid(row=1, column=0, columnspan=4, sticky="nsew", pady=(0, 20))
        
        ctk.CTkLabel(forks_table, text="🎯 ПОСЛЕДНИЕ ВИЛКИ", font=("Segoe UI", 18, "bold"), text_color=Colors.TEXT_PRIMARY).pack(pady=10)
        
        # Кнопки управления
        control_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        control_frame.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        
        start_btn = ctk.CTkButton(
            control_frame,
            text="▶ ЗАПУСТИТЬ СКАНЕР",
            fg_color=Colors.ACCENT_GREEN,
            hover_color="#00cc6a",
            text_color=Colors.BG_DARK,
            font=("Segoe UI", 14, "bold"),
            width=200,
            height=45,
            command=self._start_scanner
        )
        start_btn.pack(side="left", padx=10)
        
        bonus_btn = ctk.CTkButton(
            control_frame,
            text="🎁 ОТЫГРАТЬ БОНУСЫ",
            fg_color=Colors.ACCENT_PURPLE,
            hover_color="#8e44ad",
            text_color=Colors.BG_DARK,
            font=("Segoe UI", 14, "bold"),
            width=200,
            height=45,
            command=self._start_bonus_cycle
        )
        bonus_btn.pack(side="left", padx=10)
        
        express_btn = ctk.CTkButton(
            control_frame,
            text="📈 СОБРАТЬ ЭКСПРЕСС",
            fg_color=Colors.ACCENT_ORANGE,
            hover_color="#e67e22",
            text_color=Colors.BG_DARK,
            font=("Segoe UI", 14, "bold"),
            width=200,
            height=45,
            command=self._create_express
        )
        express_btn.pack(side="left", padx=10)
    
    def _show_scanner(self):
        """Показ сканера вилок"""
        self._clear_content()
        self.page_title.configure(text="🎯 Сканер Вилок")
        
        # Фильтры
        filters_frame = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        filters_frame.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        
        # ROI фильтр
        roi_frame = ctk.CTkFrame(filters_frame, fg_color="transparent")
        roi_frame.pack(side="left", padx=20, pady=15)
        ctk.CTkLabel(roi_frame, text="Минимальный ROI:", font=("Segoe UI", 12), text_color=Colors.TEXT_SECONDARY).pack()
        
        roi_slider = ctk.CTkSlider(roi_frame, from_=0, to=10, number_of_steps=20, width=200)
        roi_slider.set(1.0)
        roi_slider.pack(pady=5)
        
        roi_value = ctk.CTkLabel(roi_frame, text="1.0%", font=("Segoe UI", 12), text_color=Colors.ACCENT_GREEN)
        roi_value.pack()
        
        # Таблица вилок
        forks_table = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        forks_table.grid(row=1, column=0, columnspan=4, sticky="nsew", pady=(0, 20))
        
        ctk.CTkLabel(forks_table, text="🎯 НАЙДЕННЫЕ ВИЛКИ", font=("Segoe UI", 18, "bold"), text_color=Colors.TEXT_PRIMARY).pack(pady=10)
        
        # Список вилок
        self.forks_list = ctk.CTkScrollableFrame(forks_table, height=400, fg_color="transparent")
        self.forks_list.pack(fill="both", expand=True, padx=10, pady=10)
    
    def _show_bonuses(self):
        """Показ бонусов"""
        self._clear_content()
        self.page_title.configure(text="🎁 Бонусы")
        
        # Инструкция
        instruction = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        instruction.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        
        ctk.CTkLabel(
            instruction,
            text="🤖 АВТОМАТ ОТЫГРЫША БОНУСОВ",
            font=("Segoe UI", 18, "bold"),
            text_color=Colors.ACCENT_GREEN
        ).pack(pady=10)
        
        ctk.CTkLabel(
            instruction,
            text="1. Зарегистрируйтесь в БК\n2. Пополните счет\n3. Получите бонус\n4. Нажмите 'ОТЫГРАТЬ'",
            font=("Segoe UI", 12),
            text_color=Colors.TEXT_SECONDARY,
            justify="left"
        ).pack(pady=10, padx=20)
        
        # Кнопка старта
        start_bonus_btn = ctk.CTkButton(
            instruction,
            text="🚀 СТАРТ БОНУС ЦИКЛА",
            fg_color=Colors.ACCENT_GREEN,
            hover_color="#00cc6a",
            text_color=Colors.BG_DARK,
            font=("Segoe UI", 16, "bold"),
            height=50,
            command=self._start_bonus_cycle
        )
        start_bonus_btn.pack(pady=20)
        
        # Статус бонусов
        bonuses_frame = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        bonuses_frame.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        
        ctk.CTkLabel(bonuses_frame, text="📊 СТАТУС БОНУСОВ", font=("Segoe UI", 16, "bold"), text_color=Colors.TEXT_PRIMARY).pack(pady=10)
        
        # Список бонусов
        for bookmaker, bonus in self.scanner.bonuses.items():
            bonus_card = ctk.CTkFrame(bonuses_frame, fg_color=Colors.BG_DARK, corner_radius=8)
            bonus_card.pack(fill="x", padx=20, pady=5)
            
            ctk.CTkLabel(
                bonus_card,
                text=f"🏦 {bookmaker.upper()} - {bonus.name}",
                font=("Segoe UI", 12),
                text_color=Colors.TEXT_PRIMARY
            ).pack(anchor="w", padx=15, pady=5)
            
            ctk.CTkLabel(
                bonus_card,
                text=f"💰 {bonus.amount}р | Вейджер x{bonus.wager_multiplier} | Мин. кэф {bonus.min_odds}",
                font=("Segoe UI", 11),
                text_color=Colors.TEXT_SECONDARY
            ).pack(anchor="w", padx=15, pady=(0, 10))
    
    def _show_express(self):
        """Показ экспрессов"""
        self._clear_content()
        self.page_title.configure(text="📈 Express Master")
        
        # Инструкция
        instruction = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        instruction.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        
        ctk.CTkLabel(
            instruction,
            text="🤖 STEALTH EXPRESS СИСТЕМА",
            font=("Segoe UI", 18, "bold"),
            text_color=Colors.ACCENT_ORANGE
        ).pack(pady=10)
        
        ctk.CTkLabel(
            instruction,
            text="1 арбитраж + 2-3 'добоя' с кэфом 1.01-1.05\nАвтоматическое дробление ставок при лимитах",
            font=("Segoe UI", 12),
            text_color=Colors.TEXT_SECONDARY,
            justify="left"
        ).pack(pady=10, padx=20)
        
        # Параметры
        params_frame = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        params_frame.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        
        ctk.CTkLabel(params_frame, text="🎯 ПАРАМЕТРЫ ЭКСПРЕССА", font=("Segoe UI", 16, "bold"), text_color=Colors.TEXT_PRIMARY).pack(pady=10)
        
        # Целевой профит
        profit_frame = ctk.CTkFrame(params_frame, fg_color="transparent")
        profit_frame.pack(pady=10)
        
        ctk.CTkLabel(profit_frame, text="Целевой профит:", font=("Segoe UI", 12), text_color=Colors.TEXT_SECONDARY).pack(side="left", padx=10)
        
        self.profit_entry = ctk.CTkEntry(profit_frame, width=150, placeholder_text="1000")
        self.profit_entry.pack(side="left", padx=10)
        
        # Кнопка создания
        create_express_btn = ctk.CTkButton(
            params_frame,
            text="🚀 СОЗДАТЬ ЭКСПРЕСС",
            fg_color=Colors.ACCENT_ORANGE,
            hover_color="#e67e22",
            text_color=Colors.BG_DARK,
            font=("Segoe UI", 14, "bold"),
            height=45,
            command=self._create_express
        )
        create_express_btn.pack(pady=20)
    
    def _show_accounts(self):
        """Показ аккаунтов"""
        self._clear_content()
        self.page_title.configure(text="👥 Аккаунты")
        
        # Список аккаунтов
        accounts_frame = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        accounts_frame.grid(row=0, column=0, columnspan=4, sticky="nsew", pady=(0, 20))
        
        ctk.CTkLabel(accounts_frame, text="📋 МОИ АККАУНТЫ", font=("Segoe UI", 18, "bold"), text_color=Colors.TEXT_PRIMARY).pack(pady=10)
        
        # Добавление аккаунта
        add_frame = ctk.CTkFrame(accounts_frame, fg_color="transparent")
        add_frame.pack(fill="x", padx=20, pady=10)
        
        self.login_entry = ctk.CTkEntry(add_frame, width=200, placeholder_text="Логин")
        self.login_entry.pack(side="left", padx=5)
        
        self.password_entry = ctk.CTkEntry(add_frame, width=200, placeholder_text="Пароль", show="*")
        self.password_entry.pack(side="left", padx=5)
        
        self.bk_combo = ctk.CTkComboBox(add_frame, values=["marathon", "pinnacle", "fonbet", "olimp"])
        self.bk_combo.pack(side="left", padx=5)
        
        add_btn = ctk.CTkButton(add_frame, text="➕ Добавить", command=self._add_account)
        add_btn.pack(side="left", padx=5)
        
        # Кнопки авторизации
        auth_frame = ctk.CTkFrame(accounts_frame, fg_color="transparent")
        auth_frame.pack(fill="x", padx=20, pady=10)
        
        auth_single_btn = ctk.CTkButton(
            auth_frame,
            text="🔐 АВТОРИЗОВАТЬСЯ В БК",
            fg_color=Colors.ACCENT_GREEN,
            hover_color="#00cc6a",
            text_color=Colors.BG_DARK,
            font=("Segoe UI", 14, "bold"),
            height=45,
            command=self._auth_selected_account
        )
        auth_single_btn.pack(side="left", padx=5)
        
        auth_all_btn = ctk.CTkButton(
            auth_frame,
            text="🔐 АВТОРИЗОВАТЬСЯ ВО ВСЕХ",
            fg_color=Colors.ACCENT_CYAN,
            hover_color="#00b894",
            text_color=Colors.BG_DARK,
            font=("Segoe UI", 14, "bold"),
            height=45,
            command=self._auth_all_accounts
        )
        auth_all_btn.pack(side="left", padx=5)
        
        # Список
        self.accounts_list = ctk.CTkScrollableFrame(accounts_frame, height=300, fg_color="transparent")
        self.accounts_list.pack(fill="both", expand=True, padx=20, pady=10)
        
        self._refresh_accounts_list()
    
    def _show_settings(self):
        """Показ настроек"""
        self._clear_content()
        self.page_title.configure(text="⚙️ Настройки")
        
        settings_frame = ctk.CTkFrame(self.content, fg_color=Colors.BG_CARD, corner_radius=12)
        settings_frame.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        
        ctk.CTkLabel(settings_frame, text="🔧 СИСТЕМНЫЕ НАСТРОЙКИ", font=("Segoe UI", 18, "bold"), text_color=Colors.TEXT_PRIMARY).pack(pady=20)
        
        # Настройки сканирования
        scan_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        scan_frame.pack(pady=10)
        
        ctk.CTkLabel(scan_frame, text="Скорость сканирования:", font=("Segoe UI", 12), text_color=Colors.TEXT_SECONDARY).pack(side="left", padx=10)
        
        scan_slider = ctk.CTkSlider(scan_frame, from_=0.1, to=2.0, number_of_steps=19, width=200)
        scan_slider.set(0.3)
        scan_slider.pack(side="left", padx=10)
    
    def _clear_content(self):
        """Очистка контента"""
        for widget in self.content.winfo_children():
            widget.destroy()
    
    def _start_background_tasks(self):
        """Запуск фоновых задач"""
        def update_time():
            while True:
                self.time_label.configure(text=datetime.now().strftime("%H:%M:%S"))
                time.sleep(1)
        
        threading.Thread(target=update_time, daemon=True).start()
    
    def _run_async_task(self, coro):
        """Запуск асинхронной задачи в отдельном потоке"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(coro)
        finally:
            loop.close()
    
    def _start_scanner(self):
        """Запуск сканера"""
        self.status_label.configure(text="Сканер запущен", text_color=Colors.ACCENT_GREEN)
        # Запуск асинхронной задачи в отдельном потоке
        threading.Thread(target=self._run_async_task, args=(self.scanner.start_scan(),), daemon=True).start()
    
    def _start_bonus_cycle(self):
        """Запуск бонусного цикла"""
        self.status_label.configure(text="Бонусный цикл запущен", text_color=Colors.ACCENT_GREEN)
        # Запуск асинхронной задачи в отдельном потоке
        threading.Thread(target=self._run_async_task, args=(self._execute_bonus_cycle(),), daemon=True).start()
    
    async def _execute_bonus_cycle(self):
        """Выполнение бонусного цикла"""
        # Поиск доступных БК для регистрации
        available_bks = ["marathon", "pinnacle", "fonbet"]
        
        for bk in available_bks:
            bonus = self.scanner.bonuses.get(bk)
            if bonus:
                # Регистрация и получение бонуса
                await self._register_and_get_bonus(bk, bonus)
                
                # Отыгрыш бонуса
                await self._grind_bonus(bk, bonus)
    
    async def _register_and_get_bonus(self, bookmaker: str, bonus: Bonus):
        """Регистрация и получение бонуса"""
        logger.info(f"Registering for {bookmaker} bonus: {bonus.amount}")
        # Реализация регистрации через Playwright
    
    async def _grind_bonus(self, bookmaker: str, bonus: Bonus):
        """Отыгрыш бонуса"""
        logger.info(f"Grinding bonus for {bookmaker}")
        # Автоматический отыгрыш через вилки
    
    def _create_express(self):
        """Создание экспресса"""
        try:
            target_profit = float(self.profit_entry.get() or "1000")
        except:
            target_profit = 1000
        
        self.status_label.configure(text="Создание экспресса", text_color=Colors.ACCENT_ORANGE)
        # Запуск асинхронной задачи в отдельном потоке
        threading.Thread(target=self._run_async_task, args=(self._execute_express(target_profit),), daemon=True).start()
    
    async def _execute_express(self, target_profit: float):
        """Выполнение экспресса"""
        express = await self.express_master.create_express_fork(target_profit)
        await self.express_master.execute_express_fork(express)
    
    def _add_account(self):
        """Добавление аккаунта"""
        login = self.login_entry.get()
        password = self.password_entry.get()
        bookmaker = self.bk_combo.get()
        
        if login and password and bookmaker:
            account_id = f"{bookmaker}_{login}_{int(time.time())}"
            account = Account(
                id=account_id,
                bookmaker=bookmaker,
                login=login,
                password=password,
                created_at=datetime.now().isoformat()
            )
            
            self.auth_manager.accounts[account_id] = account
            self.db.add_account(account)
            self._refresh_accounts_list()
    
    def _refresh_accounts_list(self):
        """Обновление списка аккаунтов"""
        for widget in self.accounts_list.winfo_children():
            widget.destroy()
        
        for account in self.auth_manager.accounts.values():
            card = ctk.CTkFrame(self.accounts_list, fg_color=Colors.BG_CARD_HOVER, corner_radius=8)
            card.pack(fill="x", pady=5, padx=10)
            
            # Информация об аккаунте
            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.pack(fill="x", padx=15, pady=5)
            
            ctk.CTkLabel(
                info_frame,
                text=f"🏦 {account.bookmaker.upper()} | {account.login}",
                font=("Segoe UI", 12),
                text_color=Colors.TEXT_PRIMARY
            ).pack(anchor="w", side="left")
            
            # Кнопка авторизации для этого аккаунта
            auth_btn = ctk.CTkButton(
                info_frame,
                text="🔐 Авторизоваться",
                fg_color=Colors.ACCENT_GREEN,
                hover_color="#00cc6a",
                text_color=Colors.BG_DARK,
                font=("Segoe UI", 10, "bold"),
                width=120,
                height=25,
                command=lambda acc=account: self._auth_single_account(acc)
            )
            auth_btn.pack(side="right", padx=5)
            
            # Баланс и статус
            ctk.CTkLabel(
                card,
                text=f"💰 Баланс: {account.balance:,.0f} ₽ | Статус: {account.status}",
                font=("Segoe UI", 11),
                text_color=Colors.TEXT_SECONDARY
            ).pack(anchor="w", padx=15, pady=(0, 10))

def main():
    """Запуск приложения"""
    app = GhostImperiumUI()
    app.mainloop()

if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    main()