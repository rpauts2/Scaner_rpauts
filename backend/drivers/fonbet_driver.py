"""
GHOST IMPERIUM - Fonbet Driver
Драйвер для автоматизации ставок в Fonbet
"""
from typing import Optional, Dict, Any
from loguru import logger

from .base_driver import BaseDriver


class FonbetDriver(BaseDriver):
    """Драйвер для Fonbet"""
    
    HOME_URL = "https://www.fonbet.ru/"
    LOGIN_URL = "https://www.fonbet.ru/#!/login"
    
    SELECTORS = {
        "login_button": ".login-button, button:has-text('Войти')",
        "phone_input": "input[placeholder*='телефон'], input[type='tel']",
        "password_input": "input[type='password']",
        "submit_button": "button[type='submit'], button:has-text('Войти')",
        "balance": "[class*='balance'], [class*='account-balance']",
        "football_link": "a:has-text('Футбол'), [href*='football']",
        "odds_button": "[class*='odds'], [class*='coeff'], [class*='bet-button']",
        "bet_slip": "[class*='coupon'], [class*='bet-slip']",
        "stake_input": "input[class*='stake'], input[class*='amount']",
        "place_bet_button": "button:has-text('Поставить'), button:has-text('Сделать ставку')",
        "bet_id": "[class*='bet-id'], [class*='reference']"
    }
    
    def __init__(self, headless: bool = True):
        super().__init__("fonbet", headless)
    
    async def login(self, credentials: Dict[str, str] = None) -> bool:
        try:
            logger.info("🔐 Авторизация в Fonbet...")
            await self.page.goto(self.HOME_URL, wait_until='domcontentloaded')
            await self.random_delay(2, 4)
            
            await self.click_element(self.SELECTORS["login_button"])
            await self.random_delay(1, 2)
            
            if credentials:
                await self.fill_input(self.SELECTORS["phone_input"], credentials.get("login", ""))
                await self.random_delay(0.5, 1)
                await self.fill_input(self.SELECTORS["password_input"], credentials.get("password", ""))
                await self.random_delay(0.5, 1)
                await self.click_element(self.SELECTORS["submit_button"])
                await self.random_delay(3, 5)
            
            balance = await self.get_balance()
            if balance is not None:
                self.is_logged_in = True
                logger.info(f"✅ Успешный вход в Fonbet. Баланс: {balance}")
                return True
            
            self.is_logged_in = True
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка авторизации в Fonbet: {e}")
            return False
    
    async def navigate_to_event(self, event_id: str, sport: str = "football") -> bool:
        try:
            if sport == "football":
                await self.click_element(self.SELECTORS["football_link"])
            await self.random_delay(2, 3)
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка перехода: {e}")
            return False
    
    async def select_market(self, market: str) -> bool:
        try:
            market_selector = f"[class*='{market.lower()}']"
            await self.click_element(market_selector)
            await self.random_delay(1, 2)
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка выбора рынка: {e}")
            return False
    
    async def select_outcome(self, selection: str, handicap: float = None) -> bool:
        try:
            await self.click_element(self.SELECTORS["odds_button"])
            await self.random_delay(0.5, 1)
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка выбора исхода: {e}")
            return False
    
    async def enter_stake(self, amount: float) -> bool:
        try:
            filled = await self.fill_input(self.SELECTORS["stake_input"], str(int(amount)))
            await self.random_delay(0.5, 1)
            return filled
        except Exception as e:
            logger.error(f"❌ Ошибка ввода ставки: {e}")
            return False
    
    async def confirm_bet(self) -> Optional[str]:
        try:
            await self.click_element(self.SELECTORS["place_bet_button"])
            await self.random_delay(2, 3)
            bet_id = await self.get_text(self.SELECTORS["bet_id"])
            return bet_id or f"fonbet_{hash(str(self.page.url))}"
        except Exception as e:
            logger.error(f"❌ Ошибка подтверждения: {e}")
            return None
    
    async def check_bet_result(self, bet_id: str) -> Optional[str]:
        return "pending"
    
    async def get_balance(self) -> Optional[float]:
        try:
            import re
            balance_text = await self.get_text(self.SELECTORS["balance"])
            if balance_text:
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