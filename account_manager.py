"""
👻 GHOST IMPERIUM PRO - Account Manager
Система управления аккаунтами букмекеров
"""

import json
import os
import base64
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

try:
    from cryptography.fernet import Fernet
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

# ============= BOOKMAKER DEFINITIONS =============

class Bookmaker(Enum):
    MARATHON = "marathon"
    PINNACLE = "pinnacle"
    FONBET = "fonbet"
    OLIMP = "olimp"
    BET365 = "bet365"
    BETWINNER = "betwinner"
    
    @property
    def display_name(self) -> str:
        names = {
            "marathon": "🏦 Marathonbet",
            "pinnacle": "🔵 Pinnacle",
            "fonbet": "🟠 Fonbet",
            "olimp": "🟡 Olimp",
            "bet365": "⚪ Bet365",
            "betwinner": "🟢 Betwinner"
        }
        return names.get(self.value, self.value)
    
    @property
    def url(self) -> str:
        urls = {
            "marathon": "https://www.marathonbet.ru",
            "pinnacle": "https://www.pinnacle.com",
            "fonbet": "https://www.fonbet.ru",
            "olimp": "https://www.olimp.bet",
            "bet365": "https://www.bet365.com",
            "betwinner": "https://www.betwinner.com"
        }
        return urls.get(self.value, "")


@dataclass
class Account:
    """Аккаунт букмекера"""
    id: str
    bookmaker: str
    login: str
    password: str  # Зашифрован
    proxy: Optional[str] = None
    created_at: str = ""
    last_login: Optional[str] = None
    status: str = "inactive"  # active, inactive, banned, error
    balance: Optional[float] = None
    notes: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Account':
        return cls(**data)


def _parse_playwright_proxy(proxy: Optional[str]) -> Optional[Dict[str, str]]:
    """
    Парсинг строки proxy в формат, который понимает Playwright.
    Ожидаемый формат: `http://user:pass@host:port` (или без схемы).
    """
    if not proxy:
        return None

    try:
        from urllib.parse import urlparse

        normalized = proxy if "://" in proxy else f"http://{proxy}"
        u = urlparse(normalized)

        server = f"{u.scheme}://{u.hostname}:{u.port}" if u.port else f"{u.scheme}://{u.hostname}"
        result: Dict[str, str] = {"server": server}

        if u.username:
            result["username"] = u.username
        if u.password:
            result["password"] = u.password

        return result
    except Exception:
        return None


class AccountDatabase:
    """База данных аккаунтов с шифрованием"""
    
    def __init__(self, db_path: str = "data/accounts.json", key_path: str = "data/.key"):
        self.db_path = db_path
        self.key_path = key_path
        self.accounts: Dict[str, Account] = {}
        self._cipher = None
        
        # Создаём директорию
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Инициализируем шифрование
        self._init_cipher()
        
        # Загружаем аккаунты
        self._load()
    
    def _init_cipher(self):
        """Инициализация шифрования"""
        if not HAS_CRYPTO:
            return
        
        # Генерируем или загружаем ключ
        if os.path.exists(self.key_path):
            with open(self.key_path, 'rb') as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            os.makedirs(os.path.dirname(self.key_path), exist_ok=True)
            with open(self.key_path, 'wb') as f:
                f.write(key)
        
        self._cipher = Fernet(key)
    
    def _encrypt(self, text: str) -> str:
        """Шифрование пароля"""
        if not self._cipher:
            return base64.b64encode(text.encode()).decode()
        
        encrypted = self._cipher.encrypt(text.encode())
        return base64.b64encode(encrypted).decode()
    
    def _decrypt(self, encrypted: str) -> str:
        """Дешифрование пароля"""
        if not self._cipher:
            return base64.b64decode(encrypted.encode()).decode()
        
        encrypted_bytes = base64.b64decode(encrypted.encode())
        return self._cipher.decrypt(encrypted_bytes).decode()
    
    def _load(self):
        """Загрузка аккаунтов"""
        if not os.path.exists(self.db_path):
            return
        
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for acc_data in data.get('accounts', []):
                # Дешифруем пароль
                if 'password' in acc_data:
                    acc_data['password'] = self._decrypt(acc_data['password'])
                
                account = Account.from_dict(acc_data)
                self.accounts[account.id] = account
                
        except Exception as e:
            print(f"Ошибка загрузки аккаунтов: {e}")
    
    def _save(self):
        """Сохранение аккаунтов"""
        data = {
            'version': '1.0',
            'updated_at': datetime.now().isoformat(),
            'accounts': []
        }
        
        for account in self.accounts.values():
            acc_dict = account.to_dict()
            # Шифруем пароль
            acc_dict['password'] = self._encrypt(acc_dict['password'])
            data['accounts'].append(acc_dict)
        
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def add_account(self, bookmaker: str, login: str, password: str, 
                   proxy: str = None, notes: str = "") -> Account:
        """Добавление аккаунта"""
        account_id = f"{bookmaker}_{login}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        account = Account(
            id=account_id,
            bookmaker=bookmaker,
            login=login,
            password=password,
            proxy=proxy,
            notes=notes
        )
        
        self.accounts[account_id] = account
        self._save()
        
        return account
    
    def remove_account(self, account_id: str) -> bool:
        """Удаление аккаунта"""
        if account_id in self.accounts:
            del self.accounts[account_id]
            self._save()
            return True
        return False
    
    def get_account(self, account_id: str) -> Optional[Account]:
        """Получение аккаунта"""
        return self.accounts.get(account_id)
    
    def get_accounts_by_bookmaker(self, bookmaker: str) -> List[Account]:
        """Получение всех аккаунтов букмекера"""
        return [acc for acc in self.accounts.values() if acc.bookmaker == bookmaker]
    
    def get_all_accounts(self) -> List[Account]:
        """Получение всех аккаунтов"""
        return list(self.accounts.values())
    
    def update_account(self, account_id: str, **kwargs):
        """Обновление аккаунта"""
        if account_id in self.accounts:
            account = self.accounts[account_id]
            for key, value in kwargs.items():
                if hasattr(account, key):
                    setattr(account, key, value)
            self._save()
    
    def get_statistics(self) -> Dict:
        """Получение статистики"""
        stats = {
            'total': len(self.accounts),
            'by_bookmaker': {},
            'by_status': {}
        }
        
        for account in self.accounts.values():
            # По букмекерам
            if account.bookmaker not in stats['by_bookmaker']:
                stats['by_bookmaker'][account.bookmaker] = 0
            stats['by_bookmaker'][account.bookmaker] += 1
            
            # По статусам
            if account.status not in stats['by_status']:
                stats['by_status'][account.status] = 0
            stats['by_status'][account.status] += 1
        
        return stats


# ============= AUTHORIZATION ENGINES =============

class AuthResult:
    """Результат авторизации"""
    def __init__(self, success: bool, message: str = "", balance: float = None):
        self.success = success
        self.message = message
        self.balance = balance


class BaseAuthEngine:
    """Базовый движок авторизации"""
    
    bookmaker: str = ""
    
    def __init__(self):
        self.account: Optional[Account] = None
    
    async def login(self, account: Account) -> AuthResult:
        """Авторизация (переопределяется в наследниках)"""
        raise NotImplementedError
    
    async def check_balance(self, account: Account) -> Optional[float]:
        """Проверка баланса"""
        raise NotImplementedError
    
    async def logout(self, account: Account) -> bool:
        """Выход из аккаунта"""
        raise NotImplementedError


# ============= MARATHONBET AUTH =============

class MarathonAuthEngine(BaseAuthEngine):
    """Авторизация в Marathonbet"""
    
    bookmaker = "marathon"
    
    # URL и селекторы
    HOME_URL = "https://www.marathonbet.ru/ru/"
    LOGIN_URL = "https://www.marathonbet.ru/ru/login.htm"
    HOME_URLS = [
        "https://www.marathonbet.ru/ru/",
        "https://www.marathonbet.com/ru/",
        "https://marathonbet.ru/ru/",
        "https://marathonbet.com/ru/",
    ]
    
    async def login(self, account: Account) -> AuthResult:
        """
        Авторизация в Marathonbet через модальное окно на главной странице
        1. Заходим на главную страницу
        2. Кликаем "Войти" в правом верхнем углу
        3. В появившемся модальном окне вводим логин/пароль
        4. Ждём успешной авторизации
        """
        try:
            from playwright.async_api import async_playwright
            
            async with async_playwright() as p:
                # Создаём браузер
                browser = await p.chromium.launch(headless=True)
                
                # Контекст с прокси если есть
                context_kwargs = {
                    'viewport': {'width': 1920, 'height': 1080},
                    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'ignore_https_errors': True,
                }

                proxy_cfg = _parse_playwright_proxy(account.proxy)
                if proxy_cfg:
                    context_kwargs["proxy"] = proxy_cfg
                
                context = await browser.new_context(**context_kwargs)
                page = await context.new_page()
                
                # Шаг 1: Заходим на главную страницу (с fallback-доменами)
                opened_url = None
                last_open_error = None
                for url in self.HOME_URLS:
                    try:
                        await page.goto(url, wait_until='domcontentloaded', timeout=45000)
                        opened_url = url
                        break
                    except Exception as e:
                        last_open_error = e
                        continue

                if not opened_url:
                    await browser.close()
                    return AuthResult(False, f"Не удалось открыть Marathon: {last_open_error}")

                await page.wait_for_timeout(3000)  # Ждём загрузку JS
                
                # Делаем скриншот для отладки
                await page.screenshot(path="debug_marathon_1_homepage.png")
                
                # Шаг 2: Ищем и кликаем кнопку "Войти" 
                # Ищем по тексту или селектору
                login_button_found = False
                
                # Пробуем разные селекторы для кнопки входа
                button_selectors = [
                    "button:has-text('Войти')",
                    "a:has-text('Войти')",
                    "[class*='login']",
                    "[class*='sign-in']",
                    ".header-login",
                    "header a[href*='login']",
                ]
                
                for selector in button_selectors:
                    try:
                        await page.wait_for_selector(selector, timeout=3000)
                        await page.click(selector, timeout=5000)
                        login_button_found = True
                        print(f"Clicked login button with selector: {selector}")
                        break
                    except:
                        continue
                
                if not login_button_found:
                    await browser.close()
                    return AuthResult(False, f"Не найдена кнопка 'Войти' на странице ({opened_url})")
                
                await page.wait_for_timeout(2000)  # Ждём появления модального окна
                await page.screenshot(path="debug_marathon_2_modal.png")
                
                # Шаг 3: В модальном окне заполняем логин/пароль
                # Пробуем разные варианты полей
                login_filled = False
                
                # Вариант 1: Номер телефона (placeholder: "Номер телефона")
                phone_selectors = [
                    "input[placeholder*='елефон' i]",
                    "input[placeholder*='phone' i]",
                    "input[id*='phone']",
                    "input[name*='phone']",
                    "input[type='tel']",
                ]
                
                for selector in phone_selectors:
                    try:
                        await page.wait_for_selector(selector, timeout=2000)
                        await page.fill(selector, account.login, timeout=3000)
                        login_filled = True
                        print(f"Filled login with selector: {selector}")
                        break
                    except:
                        continue
                
                # Вариант 2: Email/логин (placeholder: "Электронная почта" или "Логин")
                if not login_filled:
                    email_selectors = [
                        "input[placeholder*='почта' i]",
                        "input[placeholder*='mail' i]",
                        "input[placeholder*='логин' i]",
                        "input[placeholder*='login' i]",
                        "input[name='username']",
                        "input[id='username']",
                        "input[type='email']",
                    ]
                    
                    for selector in email_selectors:
                        try:
                            await page.wait_for_selector(selector, timeout=2000)
                            await page.fill(selector, account.login, timeout=3000)
                            login_filled = True
                            print(f"Filled login with selector: {selector}")
                            break
                        except:
                            continue
                
                if not login_filled:
                    await browser.close()
                    return AuthResult(False, "Не найдено поле для ввода логина/телефона в модальном окне")
                
                # Шаг 4: Заполняем пароль
                password_filled = False
                password_selectors = [
                    "input[placeholder*='ароль' i]",
                    "input[placeholder*='password' i]",
                    "input[type='password']",
                    "input[name='password']",
                    "input[id='password']",
                ]
                
                for selector in password_selectors:
                    try:
                        await page.wait_for_selector(selector, timeout=2000)
                        await page.fill(selector, account.password, timeout=3000)
                        password_filled = True
                        print(f"Filled password with selector: {selector}")
                        break
                    except:
                        continue
                
                if not password_filled:
                    await browser.close()
                    return AuthResult(False, "Не найдено поле для ввода пароля")
                
                await page.screenshot(path="debug_marathon_3_filled.png")
                
                # Шаг 5: Нажимаем кнопку "Войти" в модальном окне
                submit_clicked = False
                submit_selectors = [
                    "button[type='submit']:has-text('Войти')",
                    "button:has-text('Войти')",
                    "input[type='submit']",
                    ".login-button",
                    "[class*='submit']",
                ]
                
                for selector in submit_selectors:
                    try:
                        await page.click(selector, timeout=3000)
                        submit_clicked = True
                        print(f"Clicked submit with selector: {selector}")
                        break
                    except:
                        continue
                
                if not submit_clicked:
                    await browser.close()
                    return AuthResult(False, "Не найдена кнопка 'Войти' в модальном окне")
                
                # Ждём результат авторизации
                await page.wait_for_timeout(5000)
                await page.screenshot(path="debug_marathon_4_result.png")
                
                # Шаг 6: Проверяем результат
                current_url = page.url
                
                # Проверяем, что кнопка "Войти" изменилась на "Кабинет" или similar
                try:
                    cabinet_btn = await page.query_selector("button:has-text('Кабинет'), button:has-text('Профиль'), button:has-text('Аккаунт')")
                    if cabinet_btn:
                        print("Login successful - cabinet button found")
                except:
                    pass
                
                # Проверяем наличие элементов баланса
                balance = await self._get_balance(page)
                
                if balance is not None:
                    await browser.close()
                    return AuthResult(True, "Успешный вход", balance)
                
                # Если баланс не найден, но URL не содержит login - считаем успешным
                if 'login' not in current_url.lower():
                    await browser.close()
                    return AuthResult(True, "Вход выполнен (баланс не найден)")
                
                await browser.close()
                return AuthResult(False, "Не удалось войти. Проверьте логин и пароль")
                
        except ImportError:
            return AuthResult(False, "Playwright не установлен. Установите: pip install playwright")
        except Exception as e:
            return AuthResult(False, f"Ошибка: {str(e)}")
    
    async def _get_balance(self, page) -> Optional[float]:
        """Получение баланса после авторизации"""
        import re
        
        # Селекторы для баланса
        balance_selectors = [
            "#auth_balance",
            ".balance-amount",
            "[class*='balance']",
            "[data-balance]",
            "#balance",
            ".account-balance",
            "[class*='available']",
        ]
        
        for selector in balance_selectors:
            try:
                await page.wait_for_selector(selector, timeout=3000)
                elements = await page.query_selector_all(selector)
                
                for element in elements:
                    text = await element.inner_text()
                    # Ищем число в тексте
                    numbers = re.findall(r'[\d\s.,]+', text)
                    for num_str in numbers:
                        clean_num = num_str.replace(' ', '').replace(',', '.').strip()
                        try:
                            value = float(clean_num)
                            if value > 0:  # Нашли положительный баланс
                                return value
                        except:
                            continue
            except:
                continue
        
        return None
    
    async def check_balance(self, account: Account) -> Optional[float]:
        """Проверка баланса"""
        result = await self.login(account)
        return result.balance


# ============= PINNACLE AUTH =============

class PinnacleAuthEngine(BaseAuthEngine):
    """Авторизация в Pinnacle"""
    
    bookmaker = "pinnacle"
    
    LOGIN_URL = "https://www.pinnacle.com/ru/login"
    HOME_URL = "https://www.pinnacle.com/ru/"
    
    SELECTORS = {
        'username': [
            "input[name='username']",
            "#username",
            "input[type='email']"
        ],
        'password': [
            "input[name='password']",
            "#password",
            "input[type='password']"
        ],
        'submit': [
            "button[type='submit']",
            "input[type='submit']"
        ],
        'balance': [
            ".balance-value",
            "[data-balance]",
            ".available-balance"
        ]
    }
    
    async def login(self, account: Account) -> AuthResult:
        """Авторизация в Pinnacle"""
        try:
            from playwright.async_api import async_playwright
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context_kwargs = {
                    'viewport': {'width': 1920, 'height': 1080}
                }
                proxy_cfg = _parse_playwright_proxy(account.proxy)
                if proxy_cfg:
                    context_kwargs["proxy"] = proxy_cfg

                context = await browser.new_context(**context_kwargs)
                page = await context.new_page()
                
                await page.goto(self.LOGIN_URL, wait_until='domcontentloaded', timeout=30000)
                await page.wait_for_timeout(2000)
                
                # Заполняем форму
                await page.fill("input[name='username']", account.login)
                await page.fill("input[name='password']", account.password)
                
                # Отправляем
                await page.click("button[type='submit']")
                await page.wait_for_timeout(3000)
                
                # Проверяем вход
                if 'login' in page.url.lower():
                    await browser.close()
                    return AuthResult(False, "Ошибка входа в Pinnacle")
                
                # Получаем баланс
                balance = None
                for selector in self.SELECTORS['balance']:
                    try:
                        element = await page.query_selector(selector)
                        if element:
                            text = await element.inner_text()
                            import re
                            numbers = re.findall(r'[\d\s.,]+', text)
                            if numbers:
                                balance = float(numbers[0].replace(' ', '').replace(',', '.'))
                                break
                    except:
                        continue
                
                await browser.close()
                return AuthResult(True, "Успешный вход", balance)
                
        except ImportError:
            return AuthResult(False, "Playwright не установлен")
        except Exception as e:
            return AuthResult(False, f"Ошибка: {str(e)}")
    
    async def check_balance(self, account: Account) -> Optional[float]:
        """Проверка баланса Pinnacle"""
        result = await self.login(account)
        return result.balance


# ============= FONBET AUTH =============

class FonbetAuthEngine(BaseAuthEngine):
    """Авторизация в Fonbet"""
    
    bookmaker = "fonbet"
    
    LOGIN_URL = "https://www.fonbet.ru/#!/login"
    HOME_URL = "https://www.fonbet.ru/"
    
    async def login(self, account: Account) -> AuthResult:
        """Авторизация в Fonbet"""
        try:
            from playwright.async_api import async_playwright
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context_kwargs = {
                    'viewport': {'width': 1920, 'height': 1080}
                }
                proxy_cfg = _parse_playwright_proxy(account.proxy)
                if proxy_cfg:
                    context_kwargs["proxy"] = proxy_cfg

                context = await browser.new_context(**context_kwargs)
                page = await context.new_page()
                
                await page.goto(self.HOME_URL, wait_until='domcontentloaded', timeout=30000)
                await page.wait_for_timeout(2000)
                
                # Fonbet использует popup для входа
                try:
                    await page.click(".login-button, button:has-text('Войти')", timeout=5000)
                    await page.wait_for_timeout(1000)
                except:
                    pass
                
                # Заполняем телефон/логин
                await page.fill("input[placeholder*='телефон' i], input[placeholder*='логин' i]", 
                              account.login)
                await page.fill("input[type='password']", account.password)
                
                await page.click("button[type='submit'], button:has-text('Войти')")
                await page.wait_for_timeout(3000)
                
                await browser.close()
                return AuthResult(True, "Успешный вход")
                
        except ImportError:
            return AuthResult(False, "Playwright не установлен")
        except Exception as e:
            return AuthResult(False, f"Ошибка: {str(e)}")


# ============= AUTH MANAGER =============

class AuthManager:
    """Менеджер авторизации"""
    
    def __init__(self, db: AccountDatabase = None):
        self.db = db or AccountDatabase()
        self.engines: Dict[str, BaseAuthEngine] = {
            'marathon': MarathonAuthEngine(),
            'pinnacle': PinnacleAuthEngine(),
            'fonbet': FonbetAuthEngine(),
        }
    
    def get_engine(self, bookmaker: str) -> Optional[BaseAuthEngine]:
        """Получение движка авторизации"""
        return self.engines.get(bookmaker.lower())
    
    async def login_account(self, account_id: str) -> AuthResult:
        """Авторизация аккаунта"""
        account = self.db.get_account(account_id)
        if not account:
            return AuthResult(False, "Аккаунт не найден")
        
        engine = self.get_engine(account.bookmaker)
        if not engine:
            return AuthResult(False, f"Движок для {account.bookmaker} не найден")
        
        # Выполняем вход
        result = await engine.login(account)
        
        # Обновляем статус
        if result.success:
            self.db.update_account(account_id, 
                                 status='active', 
                                 last_login=datetime.now().isoformat(),
                                 balance=result.balance)
        else:
            self.db.update_account(account_id, status='error')
        
        return result
    
    async def check_all_balances(self) -> Dict[str, float]:
        """Проверка балансов всех аккаунтов"""
        results = {}
        
        for account in self.db.get_all_accounts():
            engine = self.get_engine(account.bookmaker)
            if engine:
                balance = await engine.check_balance(account)
                if balance is not None:
                    self.db.update_account(account.id, balance=balance)
                    results[account.id] = balance
        
        return results


# ============= UI INTEGRATION =============

import customtkinter as ctk

class AccountUI:
    """UI для управления аккаунтами (для интеграции в premium_ui.py)"""
    
    def __init__(self, parent, auth_manager: AuthManager):
        self.parent = parent
        self.auth_manager = auth_manager
        self.selected_account = None
        
        # Стили
        self.style = {
            'frame': {'fg_color': '#12121a', 'corner_radius': 12},
            'button': {
                'fg_color': '#00ff88', 'hover_color': '#00cc6a',
                'text_color': '#0a0a0f', 'font': ('Segoe UI', 12, 'bold')
            },
            'entry': {
                'fg_color': '#0a0a0f', 'border_color': '#495057',
                'text_color': '#ffffff'
            }
        }
    
    def create_accounts_panel(self) -> ctk.CTkFrame:
        """Создание панели аккаунтов"""
        frame = ctk.CTkFrame(self.parent, **self.style['frame'])
        
        # Заголовок
        title = ctk.CTkLabel(
            frame, text="👥 Управление Аккаунтами",
            font=('Segoe UI', 18, 'bold'), text_color='#00ff88'
        )
        title.pack(anchor='w', padx=20, pady=(15, 10))
        
        # Список аккаунтов
        self.accounts_list = ctk.CTkScrollableFrame(
            frame, height=300, fg_color='transparent'
        )
        self.accounts_list.pack(fill='both', expand=True, padx=15, pady=10)
        
        self._refresh_accounts_list()
        
        # Кнопка добавления
        add_btn = ctk.CTkButton(
            frame, text="➕ Добавить Аккаунт",
            command=self._show_add_dialog,
            **self.style['button'], width=200
        )
        add_btn.pack(pady=10)
        
        return frame
    
    def _refresh_accounts_list(self):
        """Обновление списка аккаунтов"""
        for widget in self.accounts_list.winfo_children():
            widget.destroy()
        
        for account in self.auth_manager.db.get_all_accounts():
            card = self._create_account_card(account)
            card.pack(fill='x', pady=5)
    
    def _create_account_card(self, account: Account) -> ctk.CTkFrame:
        """Создание карточки аккаунта"""
        # Цвет статуса
        status_colors = {
            'active': '#00ff88',
            'inactive': '#8892b0',
            'error': '#ff4757',
            'banned': '#ff6b35'
        }
        status_color = status_colors.get(account.status, '#8892b0')
        
        card = ctk.CTkFrame(
            self.accounts_list,
            fg_color='#1a1a25',
            border_width=2,
            border_color=status_color,
            corner_radius=8
        )
        
        # Лейаут
        info_frame = ctk.CTkFrame(card, fg_color='transparent')
        info_frame.pack(side='left', fill='both', expand=True, padx=15, pady=10)
        
        # Название БК
        bk_label = ctk.CTkLabel(
            info_frame, text=Bookmaker(account.bookmaker).display_name,
            font=('Segoe UI', 14, 'bold'), text_color='#ffffff', anchor='w'
        )
        bk_label.pack(anchor='w')
        
        # Логин
        login_label = ctk.CTkLabel(
            info_frame, text=f"👤 {account.login}",
            font=('Segoe UI', 12), text_color='#8892b0', anchor='w'
        )
        login_label.pack(anchor='w')
        
        # Баланс
        balance_text = f"💰 {account.balance:,.0f} ₽" if account.balance else "💰 Не проверен"
        balance_label = ctk.CTkLabel(
            info_frame, text=balance_text,
            font=('Segoe UI', 12, 'bold'), text_color='#00d4ff', anchor='w'
        )
        balance_label.pack(anchor='w')
        
        # Кнопки
        btn_frame = ctk.CTkFrame(card, fg_color='transparent')
        btn_frame.pack(side='right', padx=10)
        
        # Кнопка входа
        login_btn = ctk.CTkButton(
            btn_frame, text="🔐 Войти", width=80, height=30,
            fg_color='#00ff88', hover_color='#00cc6a',
            text_color='#0a0a0f', font=('Segoe UI', 11, 'bold'),
            command=lambda: self._login_account(account.id)
        )
        login_btn.pack(pady=2)
        
        # Кнопка удаления
        delete_btn = ctk.CTkButton(
            btn_frame, text="🗑️", width=40, height=30,
            fg_color='#ff4757', hover_color='#cc3a47',
            text_color='#ffffff',
            command=lambda: self._delete_account(account.id)
        )
        delete_btn.pack(pady=2)
        
        return card
    
    def _show_add_dialog(self):
        """Показать диалог добавления"""
        dialog = ctk.CTkToplevel(self.parent)
        dialog.title("➕ Добавить Аккаунт")
        dialog.geometry("400x400")
        dialog.configure(fg_color='#0a0a0f')
        
        # Букмекер
        ctk.CTkLabel(dialog, text="Букмекер:", text_color='#8892b0').pack(anchor='w', padx=30, pady=(20, 5))
        
        bk_var = ctk.StringVar(value="marathon")
        bk_combo = ctk.CTkComboBox(
            dialog, variable=bk_var,
            values=["marathon", "pinnacle", "fonbet", "olimp"],
            width=300
        )
        bk_combo.pack(padx=30, pady=(0, 15))
        
        # Логин
        ctk.CTkLabel(dialog, text="Логин:", text_color='#8892b0').pack(anchor='w', padx=30, pady=(5, 5))
        login_entry = ctk.CTkEntry(dialog, width=300, placeholder_text="Введите логин")
        login_entry.pack(padx=30, pady=(0, 15))
        
        # Пароль
        ctk.CTkLabel(dialog, text="Пароль:", text_color='#8892b0').pack(anchor='w', padx=30, pady=(5, 5))
        password_entry = ctk.CTkEntry(dialog, width=300, placeholder_text="Введите пароль", show="*")
        password_entry.pack(padx=30, pady=(0, 15))
        
        # Прокси (опционально)
        ctk.CTkLabel(dialog, text="Прокси (опционально):", text_color='#8892b0').pack(anchor='w', padx=30, pady=(5, 5))
        proxy_entry = ctk.CTkEntry(dialog, width=300, placeholder_text="http://user:pass@host:port")
        proxy_entry.pack(padx=30, pady=(0, 15))
        
        # Кнопки
        def save():
            bk = bk_var.get()
            login = login_entry.get()
            password = password_entry.get()
            proxy = proxy_entry.get() if proxy_entry.get() else None
            
            if login and password:
                self.auth_manager.db.add_account(bk, login, password, proxy)
                self._refresh_accounts_list()
                dialog.destroy()
        
        btn_frame = ctk.CTkFrame(dialog, fg_color='transparent')
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame, text="💾 Сохранить", command=save,
            fg_color='#00ff88', hover_color='#00cc6a',
            text_color='#0a0a0f', width=120
        ).pack(side='left', padx=10)
        
        ctk.CTkButton(
            btn_frame, text="❌ Отмена", command=dialog.destroy,
            fg_color='#495057', hover_color='#343a40',
            text_color='#ffffff', width=120
        ).pack(side='left', padx=10)
    
    async def _login_account(self, account_id: str):
        """Вход в аккаунт"""
        import customtkinter as ctk
        result = await self.auth_manager.login_account(account_id)
        
        if result.success:
            # Показываем успех
            self._show_notification("✅ Успех!", f"Вход выполнен. Баланс: {result.balance}")
        else:
            self._show_notification("❌ Ошибка", result.message, is_error=True)
        
        self._refresh_accounts_list()
    
    def _delete_account(self, account_id: str):
        """Удаление аккаунта"""
        self.auth_manager.db.remove_account(account_id)
        self._refresh_accounts_list()
    
    def _show_notification(self, title: str, message: str, is_error: bool = False):
        """Показать уведомление"""
        import customtkinter as ctk
        
        color = '#ff4757' if is_error else '#00ff88'
        
        notification = ctk.CTkToplevel(self.parent)
        notification.geometry("300x100")
        notification.configure(fg_color='#12121a')
        
        # Убираем рамку
        notification.overrideredirect(True)
        
        # Центрируем
        notification.geometry(f"+{self.parent.winfo_x() + 200}+{self.parent.winfo_y() + 200}")
        
        frame = ctk.CTkFrame(notification, fg_color='#12121a', border_width=2, border_color=color)
        frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        ctk.CTkLabel(
            frame, text=title,
            font=('Segoe UI', 14, 'bold'), text_color=color
        ).pack(pady=(10, 5))
        
        ctk.CTkLabel(
            frame, text=message,
            font=('Segoe UI', 11), text_color='#ffffff'
        ).pack()
        
        # Закрываем через 3 секунды
        notification.after(3000, notification.destroy)


# ============= MAIN APPLICATION =============

class AccountManager:
    """Главное приложение для управления аккаунтами"""
    
    def __init__(self):
        self.db = AccountDatabase()
        self.auth = AuthManager(self.db)
    
    def run(self):
        """Запуск приложения"""
        import customtkinter as ctk
        
        # Создаём главное окно
        root = ctk.CTk()
        root.title("👻 GHOST IMPERIUM PRO - Account Manager")
        root.geometry("1200x800")
        root.configure(fg_color='#0a0a0f')
        
        # Создаём UI
        ui = AccountUI(root, self.auth)
        accounts_panel = ui.create_accounts_panel()
        accounts_panel.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Запускаем
        root.mainloop()


# ============= USAGE EXAMPLE =============

if __name__ == "__main__":
    # Пример использования
    db = AccountDatabase()
    auth = AuthManager(db)
    
    # Добавляем тестовый аккаунт
    test_acc = db.add_account(
        bookmaker="marathon",
        login="test_login",
        password="test_password",
        proxy=None
    )
    
    print(f"Создан аккаунт: {test_acc.id}")
    print(f"Всего аккаунтов: {len(db.get_all_accounts())}")
