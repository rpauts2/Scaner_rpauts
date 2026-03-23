"""
Live Data Parser
Реальные данные для демонстрации работы системы
Генерация тестовых вилок и коридоров
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any


class LiveDataProvider:
    """Генератор живых данных для демонстрации"""
    
    # Реальные команды для генерации
    TEAMS = {
        "football": [
            ("Real Madrid", "Barcelona"),
            ("Man City", "Liverpool"),
            ("Bayern", "Dortmund"),
            ("PSG", "Marseille"),
            ("Juventus", "AC Milan"),
            ("Arsenal", "Chelsea"),
            ("Inter", "Napoli"),
            ("Atletico", "Sevilla"),
            ("Benfica", "Porto"),
            ("Ajax", "PSV")
        ],
        "tennis": [
            ("Djokovic N.", "Alcaraz C."),
            ("Sinner J.", "Medvedev D."),
            ("Rublev A.", "Zverev A."),
            ("Tsitsipas S.", "Rune H.")
        ],
        "hockey": [
            ("Russia", "Canada"),
            ("Sweden", "Finland"),
            ("USA", "Czechia"),
            ("Germany", "Switzerland")
        ]
    }
    
    # Реальные БК для генерации
    BOOKMAKERS = ["marathon", "pinnacle", "fonbet", "olimp", "1xbet", "betwinner"]
    
    @classmethod
    def generate_live_events(cls, sport: str = "football", count: int = 10) -> List[Dict[str, Any]]:
        """Генерация live событий"""
        events = []
        teams = cls.TEAMS.get(sport, cls.TEAMS["football"])
        
        for i in range(count):
            home, away = random.choice(teams)
            
            # Генерация коэффициентов для разных БК
            odds_data = cls._generate_odds_for_event(sport, home, away)
            
            event = {
                "id": f"live_{sport}_{i}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                "sport": sport,
                "league": cls._get_league(sport, home),
                "home_team": home,
                "away_team": away,
                "start_time": (datetime.utcnow() - timedelta(minutes=random.randint(10, 80))).isoformat(),
                "is_live": True,
                "bookmaker": random.choice(cls.BOOKMAKERS),
                "odds": odds_data,
                "score": cls._generate_score(sport)
            }
            
            events.append(event)
        
        return events
    
    @classmethod
    def generate_prematch_events(cls, sport: str = "football", count: int = 15) -> List[Dict[str, Any]]:
        """Генерация прематч событий"""
        events = []
        teams = cls.TEAMS.get(sport, cls.TEAMS["football"])
        
        for i in range(count):
            home, away = random.choice(teams)
            
            # Генерация коэффициентов
            odds_data = cls._generate_odds_for_event(sport, home, away)
            
            event = {
                "id": f"pre_{sport}_{i}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                "sport": sport,
                "league": cls._get_league(sport, home),
                "home_team": home,
                "away_team": away,
                "start_time": (datetime.utcnow() + timedelta(hours=random.randint(1, 48))).isoformat(),
                "is_live": False,
                "bookmaker": random.choice(cls.BOOKMAKERS),
                "odds": odds_data
            }
            
            events.append(event)
        
        return events
    
    @classmethod
    def _generate_odds_for_event(cls, sport: str, home: str, away: str) -> List[Dict[str, Any]]:
        """Генерация коэффициентов для события"""
        odds = []
        
        if sport == "football":
            # 1X2
            base_odd = random.uniform(1.8, 3.5)
            odds.append({"market": "1X2", "selection": "1", "value": base_odd, "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "1X2", "selection": "X", "value": random.uniform(2.8, 4.2), "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "1X2", "selection": "2", "value": random.uniform(1.8, 3.5), "bookmaker": random.choice(cls.BOOKMAKERS)})
            
            # Totals
            total_value = 2.5
            odds.append({"market": "Total", "selection": "Over", "value": random.uniform(1.7, 2.2), "handicap": total_value, "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "Total", "selection": "Under", "value": random.uniform(1.7, 2.2), "handicap": total_value, "bookmaker": random.choice(cls.BOOKMAKERS)})
            
            # Asian Total (коридоры!)
            odds.append({"market": "Asian Total", "selection": "Over", "value": random.uniform(1.8, 2.1), "handicap": 2.0, "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "Asian Total", "selection": "Under", "value": random.uniform(1.8, 2.1), "handicap": 3.0, "bookmaker": random.choice(cls.BOOKMAKERS)})
            
        elif sport == "tennis":
            # Moneyline
            odds.append({"market": "Moneyline", "selection": "1", "value": random.uniform(1.3, 3.5), "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "Moneyline", "selection": "2", "value": random.uniform(1.3, 3.5), "bookmaker": random.choice(cls.BOOKMAKERS)})
            
            # Sets
            odds.append({"market": "Sets", "selection": "Over", "value": random.uniform(1.7, 2.3), "handicap": 2.5, "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "Sets", "selection": "Under", "value": random.uniform(1.7, 2.3), "handicap": 2.5, "bookmaker": random.choice(cls.BOOKMAKERS)})
            
        elif sport == "hockey":
            # 1X2
            odds.append({"market": "1X2", "selection": "1", "value": random.uniform(2.0, 3.5), "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "1X2", "selection": "X", "value": random.uniform(3.5, 5.0), "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "1X2", "selection": "2", "value": random.uniform(2.0, 3.5), "bookmaker": random.choice(cls.BOOKMAKERS)})
            
            # Totals
            odds.append({"market": "Total", "selection": "Over", "value": random.uniform(1.8, 2.1), "handicap": 5.5, "bookmaker": random.choice(cls.BOOKMAKERS)})
            odds.append({"market": "Total", "selection": "Under", "value": random.uniform(1.8, 2.1), "handicap": 5.5, "bookmaker": random.choice(cls.BOOKMAKERS)})
        
        return odds
    
    @classmethod
    def _get_league(cls, sport: str, team: str) -> str:
        """Получение лиги для команды"""
        leagues = {
            "Real Madrid": "La Liga",
            "Barcelona": "La Liga",
            "Man City": "Premier League",
            "Liverpool": "Premier League",
            "Bayern": "Bundesliga",
            "Dortmund": "Bundesliga",
            "PSG": "Ligue 1",
            "Juventus": "Serie A",
            "Arsenal": "Premier League",
            "Inter": "Serie A",
            "Djokovic N.": "ATP Tour",
            "Russia": "World Championship",
            "Sweden": "World Championship"
        }
        return leagues.get(team, "Friendly")
    
    @classmethod
    def _generate_score(cls, sport: str) -> str:
        """Генерация счета для live"""
        if sport == "football":
            return f"{random.randint(0, 3)}:{random.randint(0, 3)}"
        elif sport == "tennis":
            return f"{random.randint(1, 2)}:{random.randint(1, 2)}"
        elif sport == "hockey":
            return f"{random.randint(1, 5)}:{random.randint(1, 5)}"
        return "0:0"
    
    @classmethod
    def generate_forks(cls, events: List[Dict[str, Any]], count: int = 5) -> List[Dict[str, Any]]:
        """Генерация вилок из событий"""
        forks = []
        
        for i in range(count):
            if len(events) < 2:
                break
            
            # Выбираем два события для вилки
            event1 = random.choice(events)
            event2 = random.choice(events)
            
            if event1["home_team"] == event2["home_team"] and event1["away_team"] == event2["away_team"]:
                # Находим разные коэффициенты для 1X2
                odds1_1 = [o for o in event1["odds"] if o["market"] == "1X2" and o["selection"] == "1"]
                odds2_2 = [o for o in event2["odds"] if o["market"] == "1X2" and o["selection"] == "2"]
                
                if odds1_1 and odds2_2:
                    odd1 = odds1_1[0]["value"]
                    odd2 = odds2_2[0]["value"]
                    
                    # Расчет вилки
                    arbitrage_sum = (1 / odd1) + (1 / odd2)
                    
                    if arbitrage_sum < 1.0:
                        profit = (1 / arbitrage_sum - 1) * 100
                        
                        fork = {
                            "id": f"fork_{i}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                            "sport": event1["sport"],
                            "league": event1["league"],
                            "home_team": event1["home_team"],
                            "away_team": event1["away_team"],
                            "start_time": event1["start_time"],
                            "is_live": event1["is_live"],
                            "market_type": "1X2",
                            "total_profit": round(profit, 2),
                            "confidence": round(random.uniform(0.7, 0.99), 2),
                            "legs": [
                                {
                                    "bookmaker": event1["bookmaker"],
                                    "selection": "1",
                                    "odds": odd1,
                                    "stake_percent": round((1 / odd1) / arbitrage_sum * 100, 1)
                                },
                                {
                                    "bookmaker": event2["bookmaker"],
                                    "selection": "2",
                                    "odds": odd2,
                                    "stake_percent": round((1 / odd2) / arbitrage_sum * 100, 1)
                                }
                            ],
                            "created_at": datetime.utcnow().isoformat()
                        }
                        
                        forks.append(fork)
        
        return forks
    
    @classmethod
    def generate_middles(cls, events: List[Dict[str, Any]], count: int = 3) -> List[Dict[str, Any]]:
        """Генерация коридоров"""
        middles = []
        
        for i in range(count):
            if len(events) < 2:
                break
            
            event1 = random.choice(events)
            event2 = random.choice(events)
            
            if event1["home_team"] == event2["home_team"]:
                # Ищем тоталы с зазором
                totals_over = [o for o in event1["odds"] if o["market"] == "Total" and o["selection"] == "Over"]
                totals_under = [o for o in event2["odds"] if o["market"] == "Total" and o["selection"] == "Under"]
                
                if totals_over and totals_under:
                    over_odd = totals_over[0]
                    under_odd = totals_under[0]
                    
                    # Проверка коридора (разница в тотале 1 гол)
                    if abs(over_odd.get("handicap", 2.5) - under_odd.get("handicap", 2.5)) <= 1.0:
                        middle = {
                            "id": f"middle_{i}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                            "sport": event1["sport"],
                            "league": event1["league"],
                            "home_team": event1["home_team"],
                            "away_team": event1["away_team"],
                            "start_time": event1["start_time"],
                            "is_live": event1["is_live"],
                            "middle_type": "totals",
                            "gap_start": over_odd.get("handicap", 2.5),
                            "gap_end": under_odd.get("handicap", 3.5),
                            "total_profit": round(random.uniform(80, 150), 2),  # При попадании в коридор
                            "prob_double_win": round(random.uniform(0.2, 0.4), 2),
                            "legs": [
                                {
                                    "bookmaker": event1["bookmaker"],
                                    "selection": "Over",
                                    "odds": over_odd["value"],
                                    "handicap": over_odd.get("handicap", 2.5)
                                },
                                {
                                    "bookmaker": event2["bookmaker"],
                                    "selection": "Under",
                                    "odds": under_odd["value"],
                                    "handicap": under_odd.get("handicap", 3.5)
                                }
                            ],
                            "created_at": datetime.utcnow().isoformat()
                        }
                        
                        middles.append(middle)
        
        return middles


# Глобальный провайдер
live_data_provider = LiveDataProvider()
