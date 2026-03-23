"""
GHOST IMPERIUM v1.0
EXE Builder Script
Создание standalone EXE файла
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path

# Цвета для вывода
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(60)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")

def print_success(text):
    print(f"{Colors.OKGREEN}✅ {text}{Colors.ENDC}")

def print_error(text):
    print(f"{Colors.FAIL}❌ {text}{Colors.ENDC}")

def print_warning(text):
    print(f"{Colors.WARNING}⚠️ {text}{Colors.ENDC}")

def print_info(text):
    print(f"{Colors.OKCYAN}ℹ️ {text}{Colors.ENDC}")

def check_requirements():
    """Проверка установленных зависимостей"""
    print_header("ПРОВЕРКА ЗАВИСИМОСТЕЙ")
    
    required = [
        'pyinstaller',
        'flask',
        'flask_cors',
        'flask_socketio',
        'playwright',
        'pydantic',
    ]
    
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print_success(f"{package} установлен")
        except ImportError:
            missing.append(package)
            print_error(f"{package} НЕ установлен")
    
    if missing:
        print_warning(f"\nОтсутствуют пакеты: {', '.join(missing)}")
        print_info("Установите: pip install " + " ".join(missing))
        return False
    
    print_success("Все зависимости установлены!")
    return True

def install_pyinstaller():
    """Установка PyInstaller"""
    print_header("УСТАНОВКА PYINSTALLER")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print_success("PyInstaller установлен!")
        return True
    except subprocess.CalledProcessError:
        print_error("Не удалось установить PyInstaller")
        return False

def prepare_directories():
    """Подготовка директорий"""
    print_header("ПОДГОТОВКА ДИРЕКТОРИЙ")
    
    # Создание директории data если не существует
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    (data_dir / "logs").mkdir(exist_ok=True)
    (data_dir / "sessions").mkdir(exist_ok=True)
    print_success("Директория data создана")
    
    # Создание директории config если не существует
    config_dir = Path("config")
    config_dir.mkdir(exist_ok=True)
    print_success("Директория config создана")
    
    # Проверка GUI
    gui_dir = Path("gui")
    if not gui_dir.exists():
        print_error("Директория GUI не найдена!")
        return False
    
    if not (gui_dir / "app.html").exists():
        print_error("gui/app.html не найден!")
        return False
    
    print_success("GUI файлы найдены")
    return True

def build_exe():
    """Сборка EXE файла"""
    print_header("СБОРКА EXE ФАЙЛА")
    
    # Команда для сборки
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",  # Очистка перед сборкой
        "--noconfirm",  # Не спрашивать подтверждение
        "ghost.spec"  # Файл спецификации
    ]
    
    print_info("Запуск сборки...")
    print(f"Команда: {' '.join(cmd)}\n")
    
    try:
        subprocess.run(cmd, check=True)
        print_success("Сборка завершена успешно!")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Ошибка сборки: {e}")
        return False

def cleanup():
    """Очистка временных файлов"""
    print_header("ОЧИСТКА")
    
    # Удаление временных файлов PyInstaller
    build_dir = Path("build")
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print_success("build/ удалена")
    
    # Удаление spec файлов кэша
    for spec_file in Path(".").glob("*.spec"):
        if spec_file.name != "ghost.spec":
            spec_file.unlink()
            print_success(f"{spec_file.name} удален")
    
    print_success("Очистка завершена")

def show_result():
    """Показ результата"""
    print_header("РЕЗУЛЬТАТ")
    
    # Поиск EXE файла
    dist_dir = Path("dist")
    exe_files = list(dist_dir.glob("*.exe"))
    
    if exe_files:
        exe_file = exe_files[0]
        file_size = exe_file.stat().st_size / (1024 * 1024)  # MB
        
        print_success(f"EXE файл создан!")
        print_info(f"Путь: {exe_file.absolute()}")
        print_info(f"Размер: {file_size:.2f} MB")
        
        print("\n" + "="*60)
        print(f"{Colors.OKGREEN}{Colors.BOLD}🎉 GHOST IMPERIUM v1.0 ГОТОВ К ЗАПУСКУ!{Colors.ENDC}")
        print("="*60)
        print(f"\n{Colors.OKCYAN}Для запуска:{Colors.ENDC}")
        print(f"  1. Откройте: {exe_file.absolute()}")
        print(f"  2. Или через консоль: {exe_file.name}")
        print(f"\n{Colors.OKCYAN}API Server будет доступен:{Colors.ENDC}")
        print(f"  http://localhost:5000")
        print(f"\n{Colors.OKCYAN}GUI откройте в браузере:{Colors.ENDC}")
        print(f"  http://localhost:5000/gui/app.html")
        
    else:
        print_error("EXE файл не найден!")
        print_warning("Проверьте логи сборки в dist/ директории")

def main():
    """Основная функция"""
    print_header("👻 GHOST IMPERIUM v1.0 - EXE BUILDER")
    
    # Переход в директорию проекта
    project_root = Path(__file__).parent
    os.chdir(project_root)
    print_info(f"Рабочая директория: {project_root}\n")
    
    # Проверка зависимостей
    if not check_requirements():
        response = input("\nУстановить недостающие пакеты? (y/n): ")
        if response.lower() == 'y':
            install_pyinstaller()
        else:
            print_error("Сборка отменена")
            return
    
    # Подготовка директорий
    if not prepare_directories():
        print_error("Не удалось подготовить директории")
        return
    
    # Сборка
    if not build_exe():
        print_error("Сборка не удалась")
        return
    
    # Очистка
    cleanup()
    
    # Показ результата
    show_result()
    
    print("\n" + "="*60)
    print(f"{Colors.WARNING}⚠️ ВАЖНО:{Colors.ENDC}")
    print("Первый запуск может занять до 1 минуты")
    print("Все настройки сохраняются в data/settings.db")
    print("Для остановки нажмите Ctrl+C в консоли")
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Сборка отменена пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n{Colors.FAIL}❌ Критическая ошибка: {e}{Colors.ENDC}")
        sys.exit(1)
