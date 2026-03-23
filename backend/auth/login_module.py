"""
Login & Authorization Module
Правильная авторизация в БК с обходом антифрода
Сбор информации из настроек аккаунта
"""
import asyncio
import random
from typing import Dict, Optional, Any, List
from datetime import datetime, timedelta
from loguru import logger
from playwright.async_api import Page, BrowserContext


class BKAuthModule:
    """
    Модуль авторизации в букмекерских конторах
    С правильным антидетектом и сбором информации
    """
    
    # Конфигурация БК
    BOOKMAKER_CONFIG = {
        "marathon": {
            "login_url": "https://www.marathonbet.ru/ru/login",
            "username_field": "input[name='username']",
            "password_field": "input[name='password']",
            "login_button": "button[type='submit']",
            "profile_url": "https://www.marathonbet.ru/ru/profile",
            "settings_url": "https://www.marathonbet.ru/ru/settings"
        },
        "fonbet": {
            "login_url": "https://fonbet.ru",
            "username_field": "input[name='login']",
            "password_field": "input[name='password']",
            "login_button": "button[type='submit']",
            "profile_url": "https://fonbet.ru/profile",
            "settings_url": "https://fonbet.ru/settings"
        },
        "pinnacle": {
            "login_url": "https://www.pinnacle.com/ru/login",
            "username_field": "input[type='text']",
            "password_field": "input[type='password']",
            "login_button": "button[type='submit']",
            "profile_url": "https://www.pinnacle.com/ru/profile",
            "settings_url": "https://www.pinnacle.com/ru/settings"
        }
    }
    
    def __init__(self, page: Page, context: BrowserContext):
        self.page = page
        self.context = context
        self.account_info: Dict[str, Any] = {}
        self.browser_fingerprint: Dict[str, Any] = {}
    
    async def login_with_antidetect(
        self,
        bookmaker: str,
        username: str,
        password: str
    ) -> bool:
        """
        Авторизация с антидетектом
        
        Args:
            bookmaker: Название БК
            username: Логин
            password: Пароль
        
        Returns:
            True если успешно
        """
        logger.info(f"🔐 [AUTH] Авторизация в {bookmaker}...")
        
        try:
            config = self.BOOKMAKER_CONFIG.get(bookmaker)
            if not config:
                logger.error(f"❌ Конфигурация для {bookmaker} не найдена")
                return False
            
            # 1. Заходим на страницу входа
            await self.page.goto(config["login_url"], wait_until="networkidle")
            await asyncio.sleep(random.uniform(2, 4))
            
            # 2. Собираем fingerprint браузера ДО ввода данных
            await self.collect_browser_fingerprint()
            
            # 3. Имитируем человеческое поведение перед вводом
            await self.pre_login_behavior()
            
            # 4. Вводим логин с задержками
            await self.human_type(config["username_field"], username)
            
            # 5. Пауза
            await asyncio.sleep(random.uniform(1, 3))
            
            # 6. Вводим пароль с задержками
            await self.human_type(config["password_field"], password)
            
            # 7. Пауза перед кликом (имитация раздумий)
            await asyncio.sleep(random.uniform(1.5, 3.0))
            
            # 8. Кликаем кнопку входа
            await self.human_click(config["login_button"])
            
            # 9. Ждем загрузки
            await self.page.wait_for_load_state("networkidle")
            await asyncio.sleep(random.uniform(2, 4))
            
            # 10. Проверяем успешность входа
            is_logged = await self.check_login_success(bookmaker)
            
            if is_logged:
                logger.info(f"✅ [AUTH] Успешный вход в {bookmaker}")
                
                # 11. Собираем информацию из профиля
                await self.collect_profile_info(bookmaker)
                
                # 12. Проверяем настройки
                await self.check_and_update_settings(bookmaker)
                
                return True
            else:
                logger.error(f"❌ [AUTH] Не удалось войти в {bookmaker}")
                return False
            
        except Exception as e:
            logger.error(f"❌ [AUTH] Ошибка авторизации: {e}")
            return False
    
    async def human_type(self, selector: str, text: str):
        """Человеческий ввод текста с рандомизированными задержками"""
        element = await self.page.query_selector(selector)
        if not element:
            raise ValueError(f"Элемент {selector} не найден")
        
        # Клик по полю
        await element.click()
        await asyncio.sleep(random.uniform(0.3, 0.8))
        
        # Ввод текста
        for char in text:
            await self.page.keyboard.type(char)
            # Случайная задержка между символами
            await asyncio.sleep(random.uniform(0.05, 0.2))
            
            # Иногда делаем паузы посередине ввода (10% шанс)
            if random.random() < 0.1:
                await asyncio.sleep(random.uniform(0.3, 0.8))
        
        # Пауза после ввода
        await asyncio.sleep(random.uniform(0.5, 1.5))
    
    async def human_click(self, selector: str):
        """Человеческий клик с движением мыши"""
        element = await self.page.query_selector(selector)
        if not element:
            raise ValueError(f"Элемент {selector} не найден")
        
        # Получаем координаты элемента
        box = await element.bounding_box()
        if not box:
            raise ValueError("Не удалось получить координаты элемента")
        
        # Случайная точка внутри элемента
        target_x = int(box["x"] + box["width"] / 2 + random.randint(-10, 10))
        target_y = int(box["y"] + box["height"] / 2 + random.randint(-10, 10))
        
        # Движение мыши к элементу (кривая Безье)
        await self.mouse_move_bezier(target_x, target_y, duration=0.8)
        
        # Пауза перед кликом (имитация прицеливания)
        await asyncio.sleep(random.uniform(0.1, 0.3))
        
        # Клик
        await self.page.click(selector)
        
        # Пауза после клика
        await asyncio.sleep(random.uniform(0.2, 0.5))
    
    async def mouse_move_bezier(self, target_x: int, target_y: int, duration: float = 1.0):
        """Движение мыши по кривой Безье"""
        start_x, start_y = 0, 0  # Текущая позиция (упрощенно)
        
        # Контрольная точка для кривой (случайное отклонение)
        control_x = start_x + (target_x - start_x) * 0.5 + random.randint(-100, 100)
        control_y = start_y + (target_y - start_y) * 0.5 + random.randint(-100, 100)
        
        # Количество шагов (60 FPS)
        steps = int(duration * 60)
        
        for i in range(steps):
            t = i / steps
            
            # Кривая Безье 2-го порядка
            x = int(
                (1 - t) ** 2 * start_x +
                2 * (1 - t) * t * control_x +
                t ** 2 * target_x
            )
            y = int(
                (1 - t) ** 2 * start_y +
                2 * (1 - t) * t * control_y +
                t ** 2 * target_y
            )
            
            await self.page.mouse.move(x, y)
            await asyncio.sleep(duration / steps)
        
        # Финальная позиция
        await self.page.mouse.move(target_x, target_y)
    
    async def pre_login_behavior(self):
        """Имитация поведения перед входом"""
        logger.debug("[AUTH] Pre-login behavior...")
        
        # Случайные действия перед вводом данных
        actions = [
            self.random_scroll,
            self.hover_random_elements,
            self.check_url_bar
        ]
        
        # Выполняем 1-2 действия
        to_do = random.sample(actions, random.randint(1, 2))
        
        for action in to_do:
            await action()
            await asyncio.sleep(random.uniform(0.5, 1.5))
    
    async def random_scroll(self):
        """Случайный скролл"""
        await self.page.mouse.wheel(0, random.randint(100, 300))
        await asyncio.sleep(random.uniform(0.5, 1.5))
        await self.page.mouse.wheel(0, -random.randint(50, 150))
    
    async def hover_random_elements(self):
        """Наведение на случайные элементы"""
        try:
            elements = await self.page.query_selector_all("a, button, div")
            if elements:
                for _ in range(random.randint(2, 4)):
                    element = random.choice(elements[:10])
                    await element.hover()
                    await asyncio.sleep(random.uniform(0.3, 0.8))
        except Exception:
            pass
    
    async def check_url_bar(self):
        """Имитация проверки адресной строки"""
        # Просто пауза (имитация что пользователь смотрит на URL)
        await asyncio.sleep(random.uniform(0.5, 1.5))
    
    async def collect_browser_fingerprint(self):
        """Сбор информации о браузере"""
        logger.debug("[AUTH] Сбор fingerprint браузера...")
        
        try:
            # Получаем информацию через JavaScript
            fingerprint = await self.page.evaluate("""
                () => {
                    return {
                        userAgent: navigator.userAgent,
                        language: navigator.language,
                        platform: navigator.platform,
                        screenResolution: `${screen.width}x${screen.height}`,
                        colorDepth: screen.colorDepth,
                        devicePixelRatio: window.devicePixelRatio,
                        hardwareConcurrency: navigator.hardwareConcurrency,
                        deviceMemory: navigator.deviceMemory,
                        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
                        webdriver: navigator.webdriver
                    }
                }
            """)
            
            self.browser_fingerprint = fingerprint
            
            logger.info(f"✅ [AUTH] Fingerprint собран: {fingerprint['platform']}")
            
        except Exception as e:
            logger.error(f"❌ [AUTH] Ошибка сбора fingerprint: {e}")
    
    async def check_login_success(self, bookmaker: str) -> bool:
        """Проверка успешности входа"""
        try:
            # Ждем загрузки личного кабинета
            await asyncio.sleep(3)
            
            # Проверяем наличие элементов личного кабинета
            profile_indicators = [
                "[class*='profile']",
                "[class*='account']",
                "[class*='user']",
                "text=Баланс",
                "text=Balance",
                "text=Личный кабинет"
            ]
            
            for selector in profile_indicators:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        return True
                except Exception:
                    continue
            
            # Проверяем URL (если перенаправило на профиль)
            current_url = self.page.url
            if "profile" in current_url or "account" in current_url:
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ [AUTH] Ошибка проверки входа: {e}")
            return False
    
    async def collect_profile_info(self, bookmaker: str):
        """Сбор информации из профиля аккаунта"""
        logger.info(f"📋 [AUTH] Сбор информации из профиля {bookmaker}...")
        
        try:
            config = self.BOOKMAKER_CONFIG.get(bookmaker)
            if not config:
                return
            
            # Переходим в профиль
            await self.page.goto(config["profile_url"], wait_until="networkidle")
            await asyncio.sleep(random.uniform(2, 4))
            
            # Собираем информацию
            profile_info = {
                "bookmaker": bookmaker,
                "collected_at": datetime.utcnow().isoformat(),
                "fingerprint": self.browser_fingerprint
            }
            
            # Пробуем собрать данные из разных полей
            info_selectors = {
                "username": ["[class*='username']", "[name*='username']"],
                "email": ["[class*='email']", "[name*='email']"],
                "balance": ["[class*='balance']", "[class*='amount']"],
                "bonus": ["[class*='bonus']", "[class*='promo']"]
            }
            
            for key, selectors in info_selectors.items():
                for selector in selectors:
                    try:
                        element = await self.page.query_selector(selector)
                        if element:
                            text = await element.text_content()
                            if text:
                                profile_info[key] = text.strip()
                                break
                    except Exception:
                        continue
            
            self.account_info = profile_info
            
            logger.info(f"✅ [AUTH] Информация из профиля собрана: {list(profile_info.keys())}")
            
        except Exception as e:
            logger.error(f"❌ [AUTH] Ошибка сбора информации: {e}")
    
    async def check_and_update_settings(self, bookmaker: str):
        """Проверка и обновление настроек для маскировки"""
        logger.info(f"⚙️ [AUTH] Проверка настроек {bookmaker}...")
        
        try:
            config = self.BOOKMAKER_CONFIG.get(bookmaker)
            if not config:
                return
            
            # Переходим в настройки
            await self.page.goto(config["settings_url"], wait_until="networkidle")
            await asyncio.sleep(random.uniform(2, 4))
            
            # Собираем текущие настройки
            settings_info = {}
            
            # Проверяем язык
            language_selectors = ["select[name*='lang']", "[class*='language']"]
            for selector in language_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        settings_info["language"] = await element.text_content()
                        break
                except Exception:
                    continue
            
            # Проверяем часовой пояс
            timezone_selectors = ["select[name*='timezone']", "[class*='timezone']"]
            for selector in timezone_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        settings_info["timezone"] = await element.text_content()
                        break
                except Exception:
                    continue
            
            # Проверяем валюту
            currency_selectors = ["select[name*='currency']", "[class*='currency']"]
            for selector in currency_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        settings_info["currency"] = await element.text_content()
                        break
                except Exception:
                    continue
            
            logger.info(f"✅ [AUTH] Настройки проверены: {list(settings_info.keys())}")
            
            # Сохраняем в общую информацию
            self.account_info["settings"] = settings_info
            
        except Exception as e:
            logger.error(f"❌ [AUTH] Ошибка проверки настроек: {e}")
    
    def get_account_info(self) -> Dict[str, Any]:
        """Получение собранной информации"""
        return self.account_info
    
    def get_fingerprint(self) -> Dict[str, Any]:
        """Получение fingerprint браузера"""
        return self.browser_fingerprint


# Функция для быстрого использования
async def login_to_bookmaker(
    page: Page,
    context: BrowserContext,
    bookmaker: str,
    username: str,
    password: str
) -> tuple[bool, Dict[str, Any]]:
    """
    Быстрая авторизация в БК
    
    Returns:
        (success, account_info)
    """
    auth = BKAuthModule(page, context)
    
    success = await auth.login_with_antidetect(bookmaker, username, password)
    
    if success:
        account_info = auth.get_account_info()
        return True, account_info
    
    return False, {}
