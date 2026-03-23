"""
Тест API Server
"""
import requests
import time

BASE_URL = 'http://localhost:5000/api'

def test_health():
    """Тест проверки работоспособности"""
    response = requests.get(f'{BASE_URL}/health')
    assert response.status_code == 200
    assert response.json()['success'] == True
    print("✅ Health check passed")

def test_status():
    """Тест статуса системы"""
    response = requests.get(f'{BASE_URL}/status')
    assert response.status_code == 200
    print("✅ Status check passed")

def test_accounts():
    """Тест аккаунтов"""
    # Добавить аккаунт
    account = {
        'account_id': 'test_acc_1',
        'bookmaker': 'marathon',
        'login': 'test_login',
        'password': 'test_password'
    }
    response = requests.post(f'{BASE_URL}/accounts/add', json=account)
    assert response.status_code == 200
    print("✅ Add account passed")
    
    # Получить аккаунты
    response = requests.get(f'{BASE_URL}/accounts')
    assert response.status_code == 200
    print("✅ Get accounts passed")

def test_proxies():
    """Тест прокси"""
    proxy = {
        'name': 'test_proxy_1',
        'host': '123.45.67.89',
        'port': 8080,
        'type': 'https'
    }
    response = requests.post(f'{BASE_URL}/proxies/add', json=proxy)
    assert response.status_code == 200
    print("✅ Add proxy passed")

def test_settings():
    """Тест настроек"""
    # Получить настройки
    response = requests.get(f'{BASE_URL}/settings')
    assert response.status_code == 200
    print("✅ Get settings passed")
    
    # Сохранить настройки
    settings = {
        'mode': 'auto',
        'max_stake': 5000
    }
    response = requests.post(f'{BASE_URL}/settings/save', json=settings)
    assert response.status_code == 200
    print("✅ Save settings passed")

def test_forks():
    """Тест вилок"""
    response = requests.get(f'{BASE_URL}/forks')
    assert response.status_code == 200
    print("✅ Get forks passed")

def test_start_stop():
    """Тест запуска/остановки"""
    # Запуск
    response = requests.post(f'{BASE_URL}/start')
    assert response.status_code == 200
    print("✅ Start system passed")
    
    # Остановка
    response = requests.post(f'{BASE_URL}/stop')
    assert response.status_code == 200
    print("✅ Stop system passed")

if __name__ == '__main__':
    print("\n🧪 ТЕСТИРОВАНИЕ API SERVER")
    print("="*50)
    
    # Ждем запуска сервера
    print("⏳ Ожидание запуска сервера...")
    time.sleep(2)
    
    try:
        test_health()
        test_status()
        test_accounts()
        test_proxies()
        test_settings()
        test_forks()
        test_start_stop()
        
        print("\n" + "="*50)
        print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
        print("="*50)
    except Exception as e:
        print(f"\n❌ Тест провален: {e}")
