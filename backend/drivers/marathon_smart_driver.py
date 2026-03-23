"""
Marathon Smart Driver
Работает через модальное окно (как реальный юзер)
"""
import asyncio
from typing import Optional
from playwright.async_api import Page, BrowserContext
from loguru import logger

from .base_driver import BaseBookmakerDriver, register_driver


@register_driver("marathon")
class MarathonSmartDriver(BaseBookmakerDriver):
    """Умный драйвер для Marathonbet - работает через модалку"""
    
    BOOKMAKER_NAME = "marathon"
    
    # URL - заходим на главную!
    URL = "https://www.marathonbet.ru/ru/"
    
    # Селекторы для модалки
    SELECTORS = {
        # Кнопка "Войти" в шапке
        "show_login_btn": "header .login-link, .auth-login-button, a[href*='login'], button:has-text('Войти')",
        
        # Вкладка "Другой логин" в модалке
        "tab_other_login": "text='Другой логин', text='Логин', .tab-login",
        
        # Поля ввода
        "user_field": "input[name='login'], input[placeholder*='Логин'], input[placeholder*='Login'], input[type='text']",
        "pass_field": "input[name='password'], input[type='password']",
        
        # Кнопка отправки
        "submit_btn": "button.login-submit, .login-button-green, button:has-text('Войти'), button[type='submit']",
        
        # Баланс
        "balance": "#auth_balance, .balance-amount, [class*='balance'], [data-testid='balance']"
    }
    
    # Настройки
    NEEDS_SMS = False
    NEEDS_CAPTCHA = False
    NEEDS_2FA = False
    BALANCE_NEEDS_CLICK = False
    
    def __init__(self, page: Page, context: BrowserContext):
        super().__init__(page, context)
        logger.info("🏃 Marathon Smart Driver активирован")
    
    async def login(self, username: str, password: str) -> bool:
        """Вход через модальное окно (как реальный юзер)"""
        try:
            logger.info("🏃 Вход в Marathonbet через модалку...")
            
            # 1. Заходим на главную
            logger.info("🌐 Заход на главную страницу...")
            await self.page.goto(self.URL, wait_until="domcontentloaded", timeout=15000)
            await asyncio.sleep(2)
            
            # Сохраняем скриншот
            await self.page.screenshot(path="data/debug/marathon_main_before_login.png")
            
            # 2. Жмем кнопку "Войти" чтобы открылось модалка
            logger.info("🖱️ Поиск кнопки 'Войти'...")
            
            login_btn = await self._smart_find(self.SELECTORS["show_login_btn"])
            
            if login_btn:
                logger.info("✅ Кнопка найдена, кликаем...")
                await self.human_click(login_btn)
                
                # Ждем пока модалка откроется
                logger.info("⏳ Ожидание открытия модалки...")
                await asyncio.sleep(2)
                
                # Сохраняем скриншот модалки
                await self.page.screenshot(path="data/debug/marathon_modal_opened.png")
            else:
                logger.warning("⚠️ Кнопка 'Войти' не найдена!")
                return False
            
            # 3. Если по умолчанию стоит "Телефон", переключаемся на "Другой логин"
            logger.info("🔍 Поиск вкладки 'Другой логин'...")
            
            other_login_tab = await self.page.query_selector(self.SELECTORS["tab_other_login"])
            
            if other_login_tab:
                logger.info("✅ Найдена вкладка 'Другой логин', переключаемся...")
                await other_login_tab.click()
                await asyncio.sleep(1)
            
            # 4. Вводим данные с имитацией человека
            logger.info("⌨️ Ввод логина...")
            user_field = await self._smart_find(self.SELECTORS["user_field"])
            
            if not user_field:
                logger.error("❌ Поле логина не найдено!")
                await self.page.screenshot(path="data/debug/marathon_no_login_field.png")
                return False
            
            await self.human_type(user_field, username)
            
            logger.info("⌨️ Ввод пароля...")
            pass_field = await self._smart_find(self.SELECTORS["pass_field"])
            
            if not pass_field:
                logger.error("❌ Поле пароля не найдено!")
                return False
            
            await self.human_type(pass_field, password)
            
            # 5. Жмем "Войти в систему"
            logger.info("🖱️ Клик по кнопке входа...")
            submit_btn = await self._smart_find(self.SELECTORS["submit_btn"])
            
            if submit_btn:
                await self.human_click(submit_btn)
            else:
                logger.warning("⚠️ Кнопка не найдена, жмем Enter")
                await pass_field.press("Enter")
            
            # 6. Ждем авторизации
            logger.info("⏳ Ожидание авторизации...")
            
            try:
                # Ждем появления баланса
                await self.page.wait_for_selector(self.SELECTORS["balance"], timeout=10000)
                logger.info("✅ Успешный вход!")
                
                # Сохраняем скриншот после входа
                await self.page.screenshot(path="data/debug/marathon_logged_in.png")
                
                return True
                
            except asyncio.TimeoutError:
                logger.error("❌ Таймаут ожидания баланса!")
                await self.page.screenshot(path="data/debug/marathon_login_timeout.png")
                return False
            
        except Exception as e:
            logger.error(f"❌ Ошибка входа: {e}")
            await self.page.screenshot(path="data/debug/marathon_login_error.png")
            return False
    
    async def _smart_find(self, selectors: str) -> Optional:
        """Умный поиск элемента по нескольким селекторам"""
        selectors_list = [s.strip() for s in selectors.split(",")]
        
        for selector in selectors_list:
            try:
                element = await self.page.query_selector(selector)
                if element:
                    logger.debug(f"✅ Найдено: {selector}")
                    return element
            except:
                continue
        
        return None
    
    async def human_type(self, element, text: str):
        """Ввод текста с имитацией человека"""
        # Фокус
        await element.focus()
        await asyncio.sleep(0.3)
        
        # Клик
        await element.click()
        await asyncio.sleep(0.3)
        
        # Ввод по буквам с рандомными задержками
        import random
        for char in text:
            await element.type(char, delay=random.randint(50, 150))
            await asyncio.sleep(random.uniform(0.05, 0.15))
        
        await asyncio.sleep(0.5)
    
    async def human_click(self, element):
        """Клик с имитацией человека"""
        import random
        
        # Движение мыши с задержкой
        await asyncio.sleep(random.uniform(0.3, 0.7))
        
        # Клик
        await element.click()
        
        await asyncio.sleep(0.5)
    
    async def get_balance(self) -> Optional[float]:
        """Получение баланса"""
        try:
            logger.info("💰 Поиск баланса...")
            
            balance_elem = await self._smart_find(self.SELECTORS["balance"])
            
            if balance_elem:
                text = await balance_elem.text_content()
                balance = self._parse_number(text)
                
                if balance:
                    logger.info(f"✅ Баланс: {balance:,.2f}₽")
                    return balance
            
            logger.warning("⚠️ Баланс не найден")
            return None
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения баланса: {e}")
            return None
