"""
GHOST IMPERIUM v1.0
Full System Launcher
Запуск API Server + Desktop App одновременно
"""
import subprocess
import sys
import time
import os
from threading import Thread


def run_api_server():
    """Запуск API Server"""
    print("\n" + "="*60)
    print("🔧 ЗАПУСК API SERVER")
    print("="*60)
    
    # Переход в директорию проекта
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Запуск
    subprocess.run([sys.executable, "backend/api_server.py"])


def run_desktop_app():
    """Запуск Desktop App"""
    print("\n" + "="*60)
    print("🖥️ ЗАПУСК DESKTOP ПРИЛОЖЕНИЯ")
    print("="*60)
    
    # Ждем пока API Server запустится
    print("⏳ Ожидание запуска API Server (5 сек)...")
    time.sleep(5)
    
    # Переход в директорию проекта
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Запуск
    subprocess.run([sys.executable, "desktop_app.py"])


def main():
    """Основная функция"""
    print("\n" + "="*60)
    print("👻 GHOST IMPERIUM v1.0 - FULL SYSTEM LAUNCHER")
    print("="*60)
    print("\nЗапуск системы...")
    
    # Запуск API Server в отдельном потоке
    api_thread = Thread(target=run_api_server, daemon=True)
    api_thread.start()
    
    # Запуск Desktop App в основной потоке
    run_desktop_app()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Система остановлена пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Критическая ошибка: {e}")
        sys.exit(1)
