"""
Data Export Module
Экспорт данных в CSV, Excel, JSON
"""
import csv
import json
from typing import Dict, List, Any
from datetime import datetime
import os


class DataExporter:
    """Экспорт данных"""

    def __init__(self, export_dir: str = "data/exports"):
        self.export_dir = export_dir
        os.makedirs(export_dir, exist_ok=True)

    def export_to_csv(
        self,
        data: List[Dict[str, Any]],
        filename: str,
        columns: List[str] = None
    ) -> str:
        """Экспорт в CSV"""
        if not data:
            return ""

        filepath = os.path.join(self.export_dir, f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")

        if columns is None:
            columns = list(data[0].keys())

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(data)

        return filepath

    def export_to_excel(
        self,
        data: List[Dict[str, Any]],
        filename: str,
        columns: List[str] = None
    ) -> str:
        """Экспорт в Excel"""
        try:
            import pandas as pd
        except ImportError:
            raise ImportError("Установите pandas: pip install pandas")

        if not data:
            return ""

        filepath = os.path.join(
            self.export_dir,
            f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )

        df = pd.DataFrame(data)
        
        if columns:
            df = df[columns]

        df.to_excel(filepath, index=False, sheet_name="Data")

        return filepath

    def export_to_json(
        self,
        data: List[Dict[str, Any]],
        filename: str,
        indent: int = 2
    ) -> str:
        """Экспорт в JSON"""
        filepath = os.path.join(
            self.export_dir,
            f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)

        return filepath

    def export_forks_to_csv(self, forks: List[Dict[str, Any]]) -> str:
        """Экспорт вилок в CSV"""
        data = []
        for fork in forks:
            data.append({
                "id": fork.get("id", ""),
                "sport": fork.get("sport", ""),
                "league": fork.get("league", ""),
                "home_team": fork.get("home_team", ""),
                "away_team": fork.get("away_team", ""),
                "start_time": fork.get("start_time", ""),
                "market_type": fork.get("market_type", ""),
                "total_profit": fork.get("total_profit", 0),
                "confidence": fork.get("confidence", 0),
                "is_live": fork.get("is_live", False),
                "bookmakers": ", ".join([leg.get("bookmaker", "") for leg in fork.get("legs", [])]),
                "created_at": fork.get("created_at", "")
            })

        return self.export_to_csv(data, "forks")

    def export_bets_to_csv(self, bets: List[Dict[str, Any]]) -> str:
        """Экспорт ставок в CSV"""
        data = []
        for bet in bets:
            data.append({
                "id": bet.get("id", ""),
                "fork_id": bet.get("fork_id", ""),
                "account_id": bet.get("account_id", ""),
                "bookmaker": bet.get("bookmaker", ""),
                "event": bet.get("event", ""),
                "market": bet.get("market", ""),
                "selection": bet.get("selection", ""),
                "odds": bet.get("odds", 0),
                "stake": bet.get("stake", 0),
                "profit": bet.get("profit", 0),
                "status": bet.get("status", ""),
                "placed_at": bet.get("placed_at", "")
            })

        return self.export_to_csv(data, "bets")

    def export_statistics_to_excel(self, stats: Dict[str, Any]) -> str:
        """Экспорт статистики в Excel"""
        try:
            import pandas as pd
        except ImportError:
            raise ImportError("Установите pandas: pip install pandas")

        filepath = os.path.join(
            self.export_dir,
            f"statistics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )

        with pd.ExcelWriter(filepath) as writer:
            # Общая статистика
            if "total" in stats:
                pd.DataFrame([stats["total"]]).to_excel(
                    writer, sheet_name="Total", index=False
                )

            # По дням
            if "daily" in stats and stats["daily"]:
                pd.DataFrame(stats["daily"]).to_excel(
                    writer, sheet_name="Daily", index=False
                )

            # По аккаунтам
            if "accounts" in stats and stats["accounts"]:
                pd.DataFrame(stats["accounts"]).to_excel(
                    writer, sheet_name="Accounts", index=False
                )

        return filepath


# Глобальный экспортер
exporter = DataExporter()
