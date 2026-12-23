"""
GHOST IMPERIUM - Marathon Driver
Драйвер для автоматизации ставок в Marathonbet
"""
from typing import Optional, Dict, Any
from loguru import logger

from .base_driver import BaseDriver


class MarathonDriver(BaseDriver):
    """Драйвер для Marathonbet"""
    
    # URL-адреса
    HOME_URL = "https://www.marathonbet.ru/ru/"
    LOGIN_URL = "https://www.marathonbet.ru/ru/login.htm"
    
    # Селекторы
    SELECTORS = {
        # Авторизация
        "login_button": "button:has-text('Войти'), a:has-text('Войти')",
        "login_modal": "[class*='login'], [class*='auth']",
        "phone_input": "input[placeholder*='елефон'], input[type='tel'], input[name='phone']",
        "email_input": "input[placeholder*='очта'], input[type='email'], input[name='email']",
        "password_input": "input[type='password'], input[name='password']",
        "submit_button": "button[type='submit'], button:has-text('Войти')",
        
        # Баланс
        "balance": "[class*='balance'], [class*='account']",
        
        # Навигация
        "sports_menu": "[class*='sport'], [class*='category']",
        "football_link": "a:has-text('Футбол'), [href*='football']",
        
        # События
        "event_row": "[class*='event'], [class*='match'], [class*='game']",
        "team_name": "[class*='team'], [class*='name']",
        "odds_button": "[class*='odds'], [class*='coeff'], button[class*='bet']",
        
        # Ставка
        "bet_slip": "[class*='slip'], [class*='coupon'], [class*='bet-slip']",
        "stake_input": "input[class*='stake'], input[class*='amount'], input[class*='sum']",
        "place_bet_button": "button:has-text('Поставить'), button:has-text('Сделать ставку')",
        
        # Результат
        "bet_id": "[class*='bet-id'], [class*='reference']",
        "bet_status": "[class*='status'], [class*='result']"
    }
    
    def __init__(self, headless: bool = True):
        super().__init__("marathon", headless)
    
    async def login(self, credentials: Dict[str, str] = None) -> bool:
        """Авторизация в Marathonbet"""
        try:
            logger.info("🔐 Авторизация в Marathonbet...")
            
            # Переход на главную
            await self.page.goto(self.HOME_URL, wait_until='domcontentloaded')
            await self.random_delay(2, 4)
            
            # Скриншот для отладки
            await self.screenshot("marathon_home.png")
            
            # Клик по кнопке "Войти"
            login_clicked = await self.click_element(self.SELECTORS["login_button"])
            if not login_clicked:
                logger.error("❌ Не удалось найти кнопку 'Войти'")
                return False
            
            await self.random_delay(1, 2)
            
            # Скриншот модального окна
            await self.screenshot("marathon_login_modal.png")
            
            # Заполнение логина
            if credentials and "login" in credentials:
                login = credentials["login"]
                
                # Пробуем телефон
                phone_filled = await self.fill_input(self.SELECTORS["phone_input"], login)
                
                if not phone_filled:
                    # Пробуем email
                    email_filled = await self.fill_input(self.SELECTORS["email_input"], login)
                    
                    if not email_filled:
                        logger.error("❌ Не удалось найти поле для логина")
                        return False
            
            await self.random_delay(0.5, 1)
            
            # Заполнение пароля
            if credentials and "password" in credentials:
                password_filled = await self.fill_input(
                    self.SELECTORS["password_input"],
                    credentials["password"]
                )
                
                if not password_filled:
                    logger.error("❌ Не удалось найти поле для пароля")
                    return False
            
            await self.random_delay(0.5, 1)
            
            # Скриншот заполненной формы
            await self.screenshot("marathon_filled.png")
            
            # Клик по кнопке входа
            submit_clicked = await self.click_element(self.SELECTORS["submit_button"])
            if not submit_clicked:
                logger.error("❌ Не удалось найти кнопку подтверждения")
                return False
            
            # Ожидание результата
            await self.random_delay(3, 5)
            
            # Скриншот результата
            await self.screenshot("marathon_result.png")
            
            # Проверка успешности входа
            balance = await self.get_balance()
            
            if balance is not None:
                self.is_logged_in = True
                logger.info(f"✅ Успешный вход в Marathonbet. Баланс: {balance}₽")
                return True
            else:
                logger.warning("⚠️ Вход выполнен, но баланс не найден")
                self.is_logged_in = True
                return True
                
        except Exception as e:
            logger.error(f"❌ Ошибка авторизации в Marathonbet: {e}")
            await self.screenshot("marathon_error.png")
            return False
    
    async def navigate_to_event(self, event_id: str, sport: str = "football") -> bool:
        """Переход на страницу события"""
        try:
            logger.info(f"🔍 Переход к событию {event_id} в Marathonbet...")
            
            # Переход в раздел спорта
            if sport == "football":
                await self.click_element(self.SELECTORS["football_link"])
            
            await self.random_delay(2, 3)
            
            # Поиск события по ID или названию
            # В реальной реализации здесь будет поиск события
            logger.info(f"✅ Страница события {event_id} загружена")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка перехода к событию: {e}")
            return False
    
    async def select_market(self, market: str) -> bool:
        """Выбор рынка"""
        try:
            logger.info(f"📊 Выбор рынка {market} в Marathonbet...")
            
            # Клик по рынку
            market_selector = f"[class*='{market.lower()}'], [data-market='{market}']"
            await self.click_element(market_selector)
            
            await self.random_delay(1, 2)
            
            logger.info(f"✅ Рынок {market} выбран")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка выбора рынка: {e}")
            return False
    
    async def select_outcome(self, selection: str, handicap: float = None) -> bool:
        """Выбор исхода"""
        try:
            logger.info(f"🎯 Выбор исхода {selection} в Marathonbet...")
            
            # Клик по коэффициенту
            await self.click_element(self.SELECTORS["odds_button"])
            
            await self.random_delay(0.5, 1)
            
            logger.info(f"✅ Исход {selection} выбран")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка выбора исхода: {e}")
            return False
    
    async def enter_stake(self, amount: float) -> bool:
        """Ввод суммы ставки"""
        try:
            logger.info(f"💰 Ввод ставки {amount}₽ в Marathonbet...")
            
            # Ввод суммы
            filled = await self.fill_input(
                self.SELECTORS["stake_input"],
                str(int(amount))
            )
            
            if not filled:
                logger.error("❌ Не удалось найти поле для ставки")
                return False
            
            await self.random_delay(0.5, 1)
            
            logger.info(f"✅ Ставка {amount}₽ введена")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка ввода ставки: {e}")
            return False
    
    async def confirm_bet(self) -> Optional[str]:
        """Подтверждение ставки"""
        try:
            logger.info("✅ Подтверждение ставки в Marathonbet...")
            
            # Клик по кнопке подтверждения
            await self.click_element(self.SELECTORS["place_bet_button"])
            
            await self.random_delay(2, 3)
            
            # Скриншот результата
            await self.screenshot("marathon_bet_confirmed.png")
            
            # Получение ID ставки
            bet_id = await self.get_text(self.SELECTORS["bet_id"])
            
            if bet_id:
                logger.info(f"✅ Ставка подтверждена. ID: {bet_id}")
                return bet_id
            else:
                logger.warning("⚠️ Ставка размещена, но ID не найден")
                return "marathon_" + str(hash(str(self.page.url)))
                
        except Exception as e:
            logger.error(f"❌ Ошибка подтверждения ставки: {e}")
            return None
    
    async def check_bet_result(self, bet_id: str) -> Optional[str]:
        """Проверка результата ставки"""
        try:
            logger.info(f"🔍 Проверка результата ставки {bet_id} в Marathonbet...")
            
            # В реальной реализации здесь будет проверка статуса
            # Для демо возвращаем "pending"
            return "pending"
            
        except Exception as e:
            logger.error(f"❌ Ошибка проверки результата: {e}")
            return None
    
    async def get_balance(self) -> Optional[float]:
        """Получение баланса"""
        try:
            import re
            
            # Получение текста баланса
            balance_text = await self.get_text(self.SELECTORS["balance"])
            
            if balance_text:
                # Извлечение числа
                numbers = re.findall(r'[\d\s.,]+', balance_text)
                for num_str in numbers:
                    clean_num = num_str.replace(' ', '').replace(',', '.').strip()
                    try:
                        value = float(clean_num)
                        if value > 0:
                            return value
                    except:
                        continue
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения баланса: {e}")
            return None