"""
API Integration Test
Тестирование всех API интеграций
"""
import asyncio
import httpx
from dotenv import load_dotenv
import os

# Загружаем .env
load_dotenv()

# API ключи
THE_ODDS_API_KEY = os.getenv("THE_ODDS_API_KEY")
API_FOOTBALL_KEY = os.getenv("API_FOOTBALL_KEY")
SPORTMONKS_TOKEN = os.getenv("SPORTMONKS_TOKEN")


async def test_the_odds_api():
    """Тест The Odds API"""
    print("\n📡 Тестирование The Odds API...")
    
    if not THE_ODDS_API_KEY:
        print("❌ API ключ не указан!")
        return False
    
    url = "https://api.the-odds-api.com/v4/sports"
    params = {"apiKey": THE_ODDS_API_KEY}
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                sports = response.json()
                print(f"✅ The Odds API работает!")
                print(f"   Доступно видов спорта: {len(sports)}")
                return True
            else:
                print(f"❌ Ошибка: {response.status_code}")
                print(f"   {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False


async def test_api_football():
    """Тест API-Football"""
    print("\n📡 Тестирование API-Football...")
    
    if not API_FOOTBALL_KEY:
        print("❌ API ключ не указан!")
        return False
    
    url = "https://v3.football.api-sports.io/fixtures"
    params = {"live": "all"}
    headers = {"x-apisports-key": API_FOOTBALL_KEY}
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ API-Football работает!")
                print(f"   LIVE матчей: {data.get('results', 0)}")
                return True
            else:
                print(f"❌ Ошибка: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False


async def test_sportmonks():
    """Тест SportMonks"""
    print("\n📡 Тестирование SportMonks...")
    
    if not SPORTMONKS_TOKEN:
        print("❌ API токен не указан!")
        return False
    
    url = "https://api.sportmonks.com/v3/football/leagues"
    headers = {"Authorization": f"Bearer {SPORTMONKS_TOKEN}"}
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ SportMonks работает!")
                print(f"   Доступно лиг: {len(data.get('data', []))}")
                return True
            else:
                print(f"❌ Ошибка: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False


async def test_pinnacle_api():
    """Тест Pinnacle API"""
    print("\n📡 Тестирование Pinnacle API...")
    
    pinnacle_key = os.getenv("PINNACLE_API_KEY")
    
    if not pinnacle_key:
        print("⚠️ Pinnacle API ключ не указан (пропускаем)")
        return None
    
    url = "https://api.pinnacle.com/v2/sports"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                url,
                auth=httpx.BasicAuth(pinnacle_key, ""),
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ Pinnacle API работает!")
                return True
            else:
                print(f"❌ Ошибка: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False


async def main():
    """Главный тест"""
    print("="*60)
    print("🧪 ТЕСТИРОВАНИЕ API ИНТЕГРАЦИЙ")
    print("="*60)
    
    results = {
        "The Odds API": await test_the_odds_api(),
        "API-Football": await test_api_football(),
        "SportMonks": await test_sportmonks(),
        "Pinnacle": await test_pinnacle_api()
    }
    
    print("\n" + "="*60)
    print("📊 РЕЗУЛЬТАТЫ ТЕСТОВ")
    print("="*60)
    
    for api, result in results.items():
        if result is True:
            print(f"✅ {api}: РАБОТАЕТ")
        elif result is False:
            print(f"❌ {api}: ОШИБКА")
        else:
            print(f"⚠️ {api}: ПРОПУЩЕНО")
    
    # Итог
    working = sum(1 for r in results.values() if r is True)
    total = len([r for r in results.values() if r is not None])
    
    print("\n" + "="*60)
    print(f"📊 РАБОТАЕТ: {working}/{total} API")
    print("="*60)
    
    if working == total:
        print("\n✅ ВСЕ API РАБОТАЮТ! МОЖНО ЗАПУСКАТЬ!")
    else:
        print(f"\n⚠️ {total - working} API не работают. Проверьте ключи!")


if __name__ == "__main__":
    asyncio.run(main())
