"""
Personal Limit Scanner Module
Сканирование и обход персональных лимитов БК
"""
import asyncio
import re
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime, timedelta
from loguru import logger
from playwright.async_api import Page


@dataclass
class AccountLimit:
    """Персональный лимит аккаунта"""
    bookmaker: str
    account_id: str
    max_stake: float
    currency: str = "RUB"
    
    # Статус
    status: str = "active"  # active, limited, blocked
    trust_score: float = 100.0  # 0-100%
    
    # История
    last_check: Optional[datetime] = None
    last_bet: Optional[datetime] = None
    total_bets: int = 0
    limited_bets: int = 0
    
    # Ограничения
    daily_limit: Optional[float] = None
    event_limit: Optional[float] = None
    
    @property
    def is_limited(self) -> bool:
        return self.max_stake < 1000 or self.trust_score < 50
    
    @property
    def is_blocked(self) -> bool:
        return self.status == "blocked" or self.trust_score < 10


class LimitScanner:
    """
    Сканер персональных лимитов
    Обнаруживает ограничения до размещения ставки
    """
    
    # Селекторы для разных БК (нужно актуализировать)
    LIMIT_SELECTORS = {
        "marathon": [
            ".max-stake-info",
            ".error-msg",
            ".bet-limit-info",
            "[class*='limit']",
            "[class*='max-stake']"
        ],
        "fonbet": [
            ".bet-limit",
            ".max-sum",
            ".error-text",
            "[class*='limit']"
        ],
        "pinnacle": [
            ".stake-limit",
            ".error-message",
            "[class*='limit']"
        ]
    }
    
    # Текстовые паттерны для поиска лимитов
    LIMIT_PATTERNS = [
        r"Макс\.\s*ставка[:\s]*([\d,.]+)",
        r"Максимальная\s*ставка[:\s]*([\d,.]+)",
        r"Max\s*stake[:\s]*([\d,.]+)",
        r"Limit[:\s]*([\d,.]+)",
        r"Ограничение[:\s]*([\d,.]+)"
    ]
    
    def __init__(self):
        self.limits: Dict[str, AccountLimit] = {}
        self.check_history: List[Dict] = []
    
    async def check_personal_limit(
        self,
        page: Page,
        bookmaker: str,
        account_id: str,
        target_amount: float
    ) -> float:
        """
        Проверка персонального лимита
        
        Args:
            page: Playwright page
            bookmaker: Название БК
            account_id: ID аккаунта
            target_amount: Целевая сумма ставки
        
        Returns:
            Доступный лимит
        """
        logger.debug(f"[LIMIT] Проверка лимита для {bookmaker} ({target_amount}₽)")
        
        try:
            # 1. Ввод суммы ставки
            await self._enter_stake(page, target_amount)
            
            # 2. Ожидание реакции БК
            await asyncio.sleep(0.3)
            
            # 3. Поиск сообщения о лимите
            limit = await self._scan_limit_message(page, bookmaker)
            
            if limit:
                logger.warning(f"⚠️ ПЕРСОНАЛЬНЫЙ ЛИМИТ: {limit}₽ (вместо {target_amount}₽)")
                await self._update_limit(bookmaker, account_id, limit)
                return limit
            
            # 4. Если лимит не найден — проверяем через пробную ставку
            if await self._is_limited_by_ui(page):
                # БК показала ошибку только после попытки
                probe_limit = await self._probe_limit(page, bookmaker, target_amount)
                await self._update_limit(bookmaker, account_id, probe_limit)
                return probe_limit
            
            # Лимитов нет
            await self._update_limit(bookmaker, account_id, target_amount, is_limited=False)
            return target_amount
            
        except Exception as e:
            logger.error(f"[LIMIT] Ошибка проверки: {e}")
            return target_amount
    
    async def _enter_stake(self, page: Page, amount: float):
        """Ввод суммы ставки"""
        try:
            stake_input = await page.query_selector("input[class*='stake'], input[class*='bet']")
            if stake_input:
                # Очистка поля
                await stake_input.fill("")
                await asyncio.sleep(0.1)
                
                # Ввод суммы
                await stake_input.fill(str(int(amount)))
                await asyncio.sleep(0.2)
        except Exception as e:
            logger.debug(f"Не удалось ввести ставку: {e}")
    
    async def _scan_limit_message(self, page: Page, bookmaker: str) -> Optional[float]:
        """Сканирование сообщения о лимите"""
        selectors = self.LIMIT_SELECTORS.get(bookmaker, [])
        
        for selector in selectors:
            try:
                elements = await page.query_selector_all(selector)
                for element in elements:
                    text = await element.text_content()
                    limit = self._extract_limit_from_text(text)
                    if limit:
                        return limit
            except:
                continue
        
        # Поиск по всем элементам с классами containing "limit", "max", "error"
        try:
            all_elements = await page.query_selector_all("[class*='limit'], [class*='max'], [class*='error']")
            for element in all_elements:
                text = await element.text_content()
                limit = self._extract_limit_from_text(text)
                if limit and limit < 10000:  # Реалистичный лимит
                    return limit
        except:
            pass
        
        return None
    
    def _extract_limit_from_text(self, text: str) -> Optional[float]:
        """Извлечение числа из текста"""
        if not text:
            return None
        
        for pattern in self.LIMIT_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    number_str = match.group(1).replace(",", ".")
                    return float(number_str)
                except:
                    continue
        
        # Поиск любого числа в тексте
        numbers = re.findall(r'[\d,.]+', text)
        for num in numbers:
            try:
                value = float(num.replace(",", "."))
                if 10 < value < 100000:  # Реалистичный лимит
                    return value
            except:
                continue
        
        return None
    
    async def _is_limited_by_ui(self, page: Page) -> bool:
        """Проверка ограничения по UI (кнопка неактивна и т.д.)"""
        try:
            # Проверка кнопки подтверждения
            confirm_btn = await page.query_selector("button[class*='confirm'], button[class*='place']")
            if confirm_btn:
                is_disabled = await confirm_btn.get_attribute("disabled")
                if is_disabled:
                    return True
                
                # Проверка класса кнопки
                class_name = await confirm_btn.get_attribute("class")
                if "disabled" in class_name.lower() or "inactive" in class_name.lower():
                    return True
        except:
            pass
        
        return False
    
    async def _probe_limit(
        self,
        page: Page,
        bookmaker: str,
        target_amount: float
    ) -> float:
        """Пробная проверка лимита (микро-ставка)"""
        logger.debug(f"[LIMIT] Пробная проверка для {bookmaker}")
        
        # Пробуем поставить минимальную сумму
        probe_amount = 100
        
        try:
            # Ввод минимальной суммы
            await self._enter_stake(page, probe_amount)
            await asyncio.sleep(0.3)
            
            # Проверка реакции
            error = await self._get_error_message(page)
            
            if error:
                # Даже минимальная ставка не проходит
                logger.error(f"[LIMIT] Аккаунт заблокирован или лимит < {probe_amount}₽")
                return 0
            
            return probe_amount
            
        except Exception as e:
            logger.error(f"[LIMIT] Ошибка пробной проверки: {e}")
            return 0
    
    async def _get_error_message(self, page: Page) -> Optional[str]:
        """Получение сообщения об ошибке"""
        try:
            error_elements = await page.query_selector_all(
                ".error, .error-msg, .error-text, [class*='error']"
            )
            for element in error_elements:
                text = await element.text_content()
                if text and len(text) < 200:  # Фильтр мусора
                    return text
        except:
            pass
        
        return None
    
    async def _update_limit(
        self,
        bookmaker: str,
        account_id: str,
        max_stake: float,
        is_limited: bool = True
    ):
        """Обновление информации о лимите"""
        key = f"{bookmaker}_{account_id}"
        
        if key in self.limits:
            limit = self.limits[key]
            limit.max_stake = max_stake
            limit.last_check = datetime.utcnow()
            
            if is_limited:
                limit.limited_bets += 1
                limit.trust_score = max(0, limit.trust_score - 10)
                
                if limit.trust_score < 50:
                    limit.status = "limited"
                if limit.trust_score < 10:
                    limit.status = "blocked"
        else:
            self.limits[key] = AccountLimit(
                bookmaker=bookmaker,
                account_id=account_id,
                max_stake=max_stake,
                status="limited" if is_limited else "active",
                trust_score=100 if not is_limited else 50,
                last_check=datetime.utcnow()
            )
        
        # Запись в историю
        self.check_history.append({
            "timestamp": datetime.utcnow(),
            "bookmaker": bookmaker,
            "account_id": account_id,
            "max_stake": max_stake,
            "is_limited": is_limited
        })
    
    def get_limit(self, bookmaker: str, account_id: str) -> Optional[AccountLimit]:
        """Получение лимита"""
        key = f"{bookmaker}_{account_id}"
        return self.limits.get(key)
    
    def is_account_limited(self, bookmaker: str, account_id: str) -> bool:
        """Проверка ограничен ли аккаунт"""
        limit = self.get_limit(bookmaker, account_id)
        return limit.is_limited if limit else False
    
    def get_trust_score(self, bookmaker: str, account_id: str) -> float:
        """Получение Trust Score"""
        limit = self.get_limit(bookmaker, account_id)
        return limit.trust_score if limit else 100.0
    
    def get_stats(self) -> Dict[str, Any]:
        """Статистика по лимитам"""
        total_accounts = len(self.limits)
        limited_accounts = sum(1 for l in self.limits.values() if l.is_limited)
        blocked_accounts = sum(1 for l in self.limits.values() if l.is_blocked)
        
        avg_trust = (
            sum(l.trust_score for l in self.limits.values()) / total_accounts
            if total_accounts > 0 else 100.0
        )
        
        return {
            "total_accounts": total_accounts,
            "limited_accounts": limited_accounts,
            "blocked_accounts": blocked_accounts,
            "avg_trust_score": avg_trust,
            "total_checks": len(self.check_history)
        }


class LimitAdaptationStrategy:
    """
    Стратегия адаптации к лимитам
    """
    
    def __init__(self, scanner: LimitScanner):
        self.scanner = scanner
    
    def adapt_stake(
        self,
        bookmaker: str,
        account_id: str,
        calculated_stake: float
    ) -> float:
        """
        Адаптация суммы ставки под лимит
        
        Args:
            bookmaker: БК
            account_id: ID аккаунта
            calculated_stake: Рассчитанная сумма (по Келли)
        
        Returns:
            Адаптированная сумма
        """
        limit = self.scanner.get_limit(bookmaker, account_id)
        
        if not limit:
            return calculated_stake
        
        # Если аккаунт заблокирован
        if limit.is_blocked:
            logger.warning(f"Аккаунт {account_id} заблокирован в {bookmaker}")
            return 0
        
        # Если аккаунт ограничен
        if limit.is_limited:
            adapted = min(calculated_stake, limit.max_stake * 0.9)  # 90% от лимита
            logger.info(f"Адаптация ставки: {calculated_stake} → {adapted}₽ (лимит: {limit.max_stake})")
            return adapted
        
        # Если лимитов нет
        return calculated_stake
    
    def should_skip_account(
        self,
        bookmaker: str,
        account_id: str,
        required_stake: float
    ) -> bool:
        """
        Проверка: стоит ли использовать этот аккаунт
        
        Returns:
            True если пропустить аккаунт
        """
        limit = self.scanner.get_limit(bookmaker, account_id)
        
        if not limit:
            return False
        
        # Пропускаем заблокированные
        if limit.is_blocked:
            return True
        
        # Пропускаем если лимит слишком маленький
        if limit.max_stake < required_stake * 0.5:
            logger.debug(f"Лимит слишком маленький: {limit.max_stake} < {required_stake * 0.5}")
            return True
        
        return False


class AccountSwapManager:
    """
    Менеджер автоматической замены аккаунтов
    """
    
    def __init__(self, scanner: LimitScanner):
        self.scanner = scanner
        self.account_pools: Dict[str, List[str]] = {}  # bookmaker -> [account_ids]
    
    def add_account_to_pool(self, bookmaker: str, account_id: str):
        """Добавление аккаунта в пул"""
        if bookmaker not in self.account_pools:
            self.account_pools[bookmaker] = []
        
        if account_id not in self.account_pools[bookmaker]:
            self.account_pools[bookmaker].append(account_id)
            logger.info(f"Добавлен аккаунт {account_id} в пул {bookmaker}")
    
    def get_best_account(
        self,
        bookmaker: str,
        required_stake: float
    ) -> Optional[str]:
        """
        Выбор лучшего аккаунта для ставки
        
        Returns:
            ID аккаунта или None
        """
        accounts = self.account_pools.get(bookmaker, [])
        
        if not accounts:
            return None
        
        # Сортировка по Trust Score
        available = []
        for acc_id in accounts:
            limit = self.scanner.get_limit(bookmaker, acc_id)
            if limit and not limit.is_blocked:
                available.append((acc_id, limit.trust_score, limit.max_stake))
        
        if not available:
            return None
        
        # Выбор аккаунта с максимальным trust score и лимитом
        best = max(
            available,
            key=lambda x: (x[1], x[2])  # trust_score, max_stake
        )
        
        acc_id, trust, max_stake = best
        
        # Проверка достаточности лимита
        if max_stake < required_stake:
            logger.warning(f"Недостаточный лимит у {acc_id}: {max_stake} < {required_stake}")
            return None
        
        return acc_id
    
    async def swap_limited_account(
        self,
        bookmaker: str,
        old_account_id: str,
        required_stake: float
    ) -> Optional[str]:
        """
        Замена ограниченного аккаунта
        
        Returns:
            ID нового аккаунта или None
        """
        logger.info(f"Замена аккаунта для {bookmaker} (старый: {old_account_id})")
        
        new_account = self.get_best_account(bookmaker, required_stake)
        
        if new_account and new_account != old_account_id:
            logger.info(f"✅ Замена: {old_account_id} → {new_account}")
            return new_account
        
        logger.warning(f"Не удалось найти замену для {old_account_id}")
        return None


# Глобальные объекты
limit_scanner = LimitScanner()
limit_adapter = LimitAdaptationStrategy(limit_scanner)
account_swap = AccountSwapManager(limit_scanner)
