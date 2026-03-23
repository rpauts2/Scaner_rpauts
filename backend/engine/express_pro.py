"""
Express Pro Module
Последовательный арбитраж (Time-Chain-Hedge)
Обход лимитов через экспрессы с пошаговым перекрытием
"""
import asyncio
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from loguru import logger


@dataclass
class ChainEvent:
    """Событие в цепочке"""
    event_id: str
    sport: str
    league: str
    home_team: str
    away_team: str
    start_time: datetime
    market: str
    selection: str
    odds: float
    bookmaker: str
    
    # Статус
    status: str = "pending"  # pending, won, lost, hedged
    hedge_placed: bool = False
    hedge_stake: float = 0.0
    hedge_odds: float = 0.0
    
    # Результаты
    actual_result: Optional[str] = None  # "won" или "lost"


@dataclass
class ExpressChain:
    """Цепочка экспресса с пошаговым хеджированием"""
    id: str
    bookmaker_express: str  # БК где ставим экспресс (Марафон)
    bookmaker_hedge: str    # БК где хеджируем (Pinnacle)
    
    # События цепочки
    events: List[ChainEvent] = field(default_factory=list)
    
    # Финансы
    express_stake: float = 0.0
    express_odds: float = 0.0
    potential_payout: float = 0.0
    
    # Хеджирование
    total_hedge_stake: float = 0.0
    guaranteed_profit: float = 0.0
    
    # Статус
    status: str = "building"  # building, active, completed, closed
    current_step: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    @property
    def is_active(self) -> bool:
        return self.status == "active" and self.current_step < len(self.events)
    
    @property
    def next_event(self) -> Optional[ChainEvent]:
        if self.current_step < len(self.events):
            return self.events[self.current_step]
        return None
    
    @property
    def profit_locked(self) -> float:
        """Зафиксированный профит на текущем шаге"""
        if self.current_step == 0:
            return 0.0
        
        # Сумма всех хеджей + потенциальный выигрыш
        hedged_amount = sum(e.hedge_stake * e.hedge_odds for e in self.events[:self.current_step] if e.hedge_placed)
        return hedged_amount - self.total_hedge_stake


@dataclass
class HedgeCalculation:
    """Расчет хеджирования для шага"""
    event: ChainEvent
    hedge_stake: float
    hedge_odds: float
    profit_if_hedge_wins: float
    profit_if_express_wins: float
    guaranteed_profit: float


class ExpressProFinder:
    """
    Поиск и управление последовательными экспрессами
    """
    
    # Минимальное время между событиями (часы)
    MIN_GAP_HOURS = 2.0
    
    # Максимальное время между событиями (часы)
    MAX_GAP_HOURS = 6.0
    
    # Минимальное количество событий в цепочке
    MIN_EVENTS = 3
    
    # Максимальное количество событий
    MAX_EVENTS = 5
    
    # Минимальный кэф каждого события
    MIN_ODDS = 1.8
    
    # Максимальный кэф каждого события
    MAX_ODDS = 3.5
    
    # Минимальный общий кэф экспресса
    MIN_TOTAL_ODDS = 6.0
    
    def __init__(self):
        self.active_chains: Dict[str, ExpressChain] = {}
        self.completed_chains: List[ExpressChain] = []
    
    def find_time_chain(
        self,
        events: List[Dict[str, Any]],
        bookmaker: str
    ) -> Optional[ExpressChain]:
        """
        Поиск цепочки из 3-5 событий с временными зазорами
        
        Args:
            events: Список событий
            bookmaker: БК для экспресса
        
        Returns:
            ExpressChain или None
        """
        # Сортировка по времени
        sorted_events = sorted(events, key=lambda x: x['start_time'])
        
        # Поиск цепочки
        chains = []
        current_chain = []
        
        for event in sorted_events:
            # Проверка критериев
            if not self._event_suitable(event):
                continue
            
            # Проверка временного зазора
            if current_chain:
                last_time = current_chain[-1]['start_time']
                gap = (event['start_time'] - last_time).total_seconds() / 3600
                
                if gap < self.MIN_GAP_HOURS or gap > self.MAX_GAP_HOURS:
                    # Слишком близко или далеко — начинаем новую цепочку
                    current_chain = []
            
            current_chain.append(event)
            
            # Цепочка набрана
            if len(current_chain) >= self.MIN_EVENTS:
                chains.append(current_chain[:])
                
                # Пробуем набрать еще
                if len(current_chain) >= self.MAX_EVENTS:
                    current_chain = []
        
        if not chains:
            return None
        
        # Выбор лучшей цепочки (по общему кэфу)
        best_chain = max(chains, key=lambda c: self._calculate_total_odds(c))
        
        # Создание объекта
        chain = self._create_chain(best_chain, bookmaker)
        
        logger.info(f"🚂 Найдена цепочка: {len(chain.events)} событий, общий кэф {chain.express_odds:.2f}")
        
        return chain
    
    def _event_suitable(self, event: Dict) -> bool:
        """Проверка пригодности события"""
        odds = event.get('odds', [])
        
        # Поиск подходящего рынка с нужным кэфом
        suitable = [
            o for o in odds
            if self.MIN_ODDS <= o.get('value', 0) <= self.MAX_ODDS
        ]
        
        return len(suitable) > 0
    
    def _calculate_total_odds(self, events: List[Dict]) -> float:
        """Расчет общего кэфа экспресса"""
        total = 1.0
        
        for event in events:
            # Выбор лучшего кэфа
            odds = event.get('odds', [])
            suitable = [
                o['value'] for o in odds
                if self.MIN_ODDS <= o.get('value', 0) <= self.MAX_ODDS
            ]
            
            if suitable:
                total *= max(suitable)
        
        return total
    
    def _create_chain(
        self,
        events: List[Dict],
        bookmaker: str
    ) -> ExpressChain:
        """Создание объекта цепочки"""
        chain = ExpressChain(
            id=f"chain_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            bookmaker_express=bookmaker,
            bookmaker_hedge="pinnacle",  # По умолчанию
            express_stake=0.0,
            express_odds=self._calculate_total_odds(events)
        )
        
        # Добавление событий
        for event in events:
            odds = event.get('odds', [])
            suitable = [
                o for o in odds
                if self.MIN_ODDS <= o.get('value', 0) <= self.MAX_ODDS
            ]
            
            best_odd = max(suitable, key=lambda x: x['value'])
            
            chain_event = ChainEvent(
                event_id=event['id'],
                sport=event.get('sport', 'football'),
                league=event.get('league', ''),
                home_team=event.get('home_team', ''),
                away_team=event.get('away_team', ''),
                start_time=event['start_time'],
                market=best_odd['market'],
                selection=best_odd['selection'],
                odds=best_odd['value'],
                bookmaker=bookmaker
            )
            
            chain.events.append(chain_event)
        
        chain.potential_payout = chain.express_stake * chain.express_odds
        
        return chain
    
    async def calculate_step_hedge(
        self,
        chain: ExpressChain,
        step_index: int,
        hedge_odds: float
    ) -> HedgeCalculation:
        """
        Расчет хеджирования для текущего шага
        
        Args:
            chain: Цепочка
            step_index: Индекс шага (0-based)
            hedge_odds: Кэф для хеджа в другой БК
        
        Returns:
            HedgeCalculation
        """
        if step_index >= len(chain.events):
            raise ValueError("Шаг вне диапазона")
        
        event = chain.events[step_index]
        
        # Текущий вес экспресса на этом шаге
        current_express_odds = 1.0
        for i in range(step_index + 1):
            current_express_odds *= chain.events[i].odds
        
        # Оставшиеся события
        remaining_odds = chain.express_odds / current_express_odds
        
        # Расчет суммы хеджа
        # Формула: hedge_stake = (express_stake * current_express_odds) / hedge_odds
        # Это гарантирует возврат ставки при проигрыше текущего события
        
        potential_win = chain.express_stake * current_express_odds
        hedge_stake = potential_win / hedge_odds
        
        # Профит если хедж выигрывает
        profit_if_hedge_wins = (hedge_stake * hedge_odds) - chain.express_stake - chain.total_hedge_stake
        
        # Профит если экспресс выигрывает (идем дальше)
        profit_if_express_wins = (chain.express_stake * chain.express_odds) - chain.express_stake - chain.total_hedge_stake - hedge_stake
        
        # Гарантированный профит (если все хеджи сыграны правильно)
        guaranteed_profit = profit_if_hedge_wins
        
        return HedgeCalculation(
            event=event,
            hedge_stake=hedge_stake,
            hedge_odds=hedge_odds,
            profit_if_hedge_wins=profit_if_hedge_wins,
            profit_if_express_wins=profit_if_express_wins,
            guaranteed_profit=guaranteed_profit
        )
    
    async def execute_hedge_step(
        self,
        chain: ExpressChain,
        step_index: int,
        hedge_odds: float,
        place_bet_func: callable
    ) -> bool:
        """
        Выполнение хеджирования шага
        
        Args:
            chain: Цепочка
            step_index: Индекс шага
            hedge_odds: Кэф для хеджа
            place_bet_func: Функция размещения ставки
        
        Returns:
            True если успешно
        """
        # Расчет
        hedge_calc = await self.calculate_step_hedge(chain, step_index, hedge_odds)
        
        logger.info(
            f"🛡️ Хеджирование шага {step_index + 1}/{len(chain.events)}: "
            f"ставка {hedge_calc.hedge_stake:.2f}₽ @ {hedge_calc.hedge_odds:.2f}"
        )
        
        # Размещение хеджа
        success = await place_bet_func(
            bookmaker=chain.bookmaker_hedge,
            event_id=hedge_calc.event.event_id,
            market=hedge_calc.event.market,
            selection=self._get_opposite_selection(hedge_calc.event.selection),
            odds=hedge_calc.hedge_odds,
            stake=hedge_calc.hedge_stake
        )
        
        if success:
            # Обновление цепочки
            chain.events[step_index].hedge_placed = True
            chain.events[step_index].hedge_stake = hedge_calc.hedge_stake
            chain.events[step_index].hedge_odds = hedge_calc.hedge_odds
            
            chain.total_hedge_stake += hedge_calc.hedge_stake
            chain.current_step = step_index + 1
            
            logger.info(f"✅ Хедж размещен. Гарантированный профит: {hedge_calc.guaranteed_profit:.2f}₽")
        
        return success
    
    def _get_opposite_selection(self, selection: str) -> str:
        """Противоположный исход"""
        opposites = {
            "1": "X2",
            "2": "1X",
            "X": "12",
            "Over": "Under",
            "Under": "Over",
            "Home": "Away",
            "Away": "Home"
        }
        return opposites.get(selection, selection)
    
    def start_chain(self, chain: ExpressChain, stake: float):
        """Запуск цепочки"""
        chain.express_stake = stake
        chain.potential_payout = stake * chain.express_odds
        chain.status = "active"
        chain.current_step = 0
        
        self.active_chains[chain.id] = chain
        
        logger.info(
            f"🚀 Цепочка запущена: {stake}₽ на экспресс с кэфом {chain.express_odds:.2f}. "
            f"Потенциальный выигрыш: {chain.potential_payout:.2f}₽"
        )
    
    async def process_event_result(
        self,
        chain_id: str,
        event_id: str,
        result: str
    ) -> str:
        """
        Обработка результата события
        
        Args:
            chain_id: ID цепочки
            event_id: ID события
            result: Результат ("won" или "lost")
        
        Returns:
            Статус: "continue", "profit_taken", "chain_lost"
        """
        chain = self.active_chains.get(chain_id)
        if not chain:
            return "not_found"
        
        # Поиск события в цепочке
        event_index = next(
            (i for i, e in enumerate(chain.events) if e.event_id == event_id),
            None
        )
        
        if event_index is None:
            return "event_not_found"
        
        event = chain.events[event_index]
        event.actual_result = result
        
        if result == "lost":
            # Событие проиграло — хедж сыграл!
            logger.info(f"✅ Событие проиграло. Хедж выиграл! Профит зафиксирован.")
            
            chain.status = "completed"
            chain.completed_at = datetime.utcnow()
            
            # Перемещение в завершенные
            self.completed_chains.append(chain)
            del self.active_chains[chain_id]
            
            return "profit_taken"
        
        else:
            # Событие выиграло — идем дальше
            logger.info(f"⏭️ Событие выиграло. Переход к следующему шагу.")
            
            chain.current_step = event_index + 1
            
            if chain.current_step >= len(chain.events):
                # Все события выиграли — экспресс доехал!
                logger.info(f"🎉 ЭКСПРЕСС ДОЕХАЛ! Выигрыш: {chain.potential_payout:.2f}₽")
                
                chain.status = "completed"
                chain.completed_at = datetime.utcnow()
                
                self.completed_chains.append(chain)
                del self.active_chains[chain_id]
                
                return "express_won"
            
            return "continue"
    
    def get_chain_stats(self) -> Dict[str, Any]:
        """Статистика по цепочкам"""
        active = len(self.active_chains)
        completed = len(self.completed_chains)
        
        total_profit = sum(
            c.guaranteed_profit for c in self.completed_chains
            if c.guaranteed_profit > 0
        )
        
        total_loss = sum(
            c.express_stake + c.total_hedge_stake for c in self.completed_chains
            if c.guaranteed_profit <= 0
        )
        
        return {
            "active_chains": active,
            "completed_chains": completed,
            "total_profit": total_profit,
            "total_loss": total_loss,
            "net_profit": total_profit - total_loss,
            "success_rate": (
                sum(1 for c in self.completed_chains if c.guaranteed_profit > 0) / completed
                if completed > 0 else 0
            )
        }


# Глобальный объект
express_pro_finder = ExpressProFinder()
