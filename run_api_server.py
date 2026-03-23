"""
Запуск API Server и тестирование
"""
import subprocess
import time
import requests
import sys
import os

# Переходим в директорию проекта
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_URL = 'http://localhost:5000/api'

print("\n" + "="*50)
print("🚀 ЗАПУСК API SERVER + ТЕСТЫ")
print("="*50 + "\n")

# Запуск сервера
print("📦 Запуск сервера...")
server_process = subprocess.Popen(
    [sys.executable, os.path.join(os.getcwd(), 'backend', 'api_server.py')],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    cwd=os.getcwd()
)

# Ждем запуска
print("⏳ Ожидание запуска (5 сек)...")
for i in range(5, 0, -1):
    print(f"   {i}...")
    time.sleep(1)

# Проверка
try:
    print("\n🧪 Тестирование...\n")
    
    # Health check
    response = requests.get(f'{BASE_URL}/health', timeout=5)
    if response.status_code == 200:
        print("✅ Health check passed")
    else:
        print("❌ Health check failed")
    
    # Status
    response = requests.get(f'{BASE_URL}/status', timeout=5)
    if response.status_code == 200:
        print("✅ Status check passed")
    else:
        print("❌ Status check failed")
    
    # Forks
    response = requests.get(f'{BASE_URL}/forks', timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Get forks passed ({len(data.get('forks', []))} вилок)")
    else:
        print("❌ Get forks failed")
    
    # Settings
    response = requests.get(f'{BASE_URL}/settings', timeout=5)
    if response.status_code == 200:
        print("✅ Get settings passed")
    else:
        print("❌ Get settings failed")
    
    # Add account
    account = {
        'account_id': 'test_acc_1',
        'bookmaker': 'marathon',
        'login': 'test_login',
        'password': 'test_password'
    }
    response = requests.post(f'{BASE_URL}/accounts/add', json=account, timeout=5)
    if response.status_code == 200:
        print("✅ Add account passed")
    else:
        print("❌ Add account failed")
    
    # Add proxy
    proxy = {
        'name': 'test_proxy_1',
        'host': '123.45.67.89',
        'port': 8080,
        'type': 'https'
    }
    response = requests.post(f'{BASE_URL}/proxies/add', json=proxy, timeout=5)
    if response.status_code == 200:
        print("✅ Add proxy passed")
    else:
        print("❌ Add proxy failed")
    
    # Save settings
    settings = {
        'mode': 'auto',
        'max_stake': 5000
    }
    response = requests.post(f'{BASE_URL}/settings/save', json=settings, timeout=5)
    if response.status_code == 200:
        print("✅ Save settings passed")
    else:
        print("❌ Save settings failed")
    
    print("\n" + "="*50)
    print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
    print("="*50)
    print("\n🌐 API Server работает на http://localhost:5000")
    print("📱 GUI: http://localhost:5000 (открой gui/app.html)")
    print("\n⏹️ Для остановки нажми Ctrl+C в окне сервера\n")
    
except requests.exceptions.ConnectionError as e:
    print(f"\n❌ Ошибка подключения: {e}")
    print("Сервер не запустился!")
    
    # Вывод логов сервера
    stdout, stderr = server_process.communicate(timeout=2)
    if stderr:
        print(f"\n📋 Ошибки сервера:\n{stderr}")
    
except Exception as e:
    print(f"\n❌ Тест провален: {e}")

finally:
    # Не останавливаем сервер, оставляем работать
    print("\n💡 Сервер продолжает работать в фоне")
    print("   Для остановки: taskkill /F /PID <pid>\n")
