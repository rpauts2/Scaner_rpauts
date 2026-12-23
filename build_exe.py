"""
GHOST IMPERIUM v1.0 - EXE Builder
Production-ready executable builder
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# Project structure
PROJECT_ROOT = Path(__file__).parent
BACKEND_DIR = PROJECT_ROOT / "backend"
DATA_DIR = PROJECT_ROOT / "data"
DIST_DIR = PROJECT_ROOT / "dist"
BUILD_DIR = PROJECT_ROOT / "build"

# Files to include in the executable
MAIN_SCRIPTS = [
    "premium_ui.py",
    "simple_ui.py", 
    "api_server.py",
]

BACKEND_MODULES = [
    "backend/__init__.py",
    "backend/api_server.py",
    "backend/main.py",
    "backend/config.py",
    "backend/settings_manager.py",
    "backend/bonus/__init__.py",
    "backend/bonus/optimized_bonus_system.py",
    "backend/bonus/bonus_api.py",
    "backend/bonus/bonus_hunter.py",
    "backend/bonus/bonus_hunt_2.py",
    "backend/bonus/bonus_hunt_3.py",
    "backend/bonus/wagering_engine.py",
]

DATA_FILES = [
    "data/accounts.json",
    "data/.key",
]

# Hidden imports for PyInstaller
HIDDEN_IMPORTS = [
    "flask",
    "flask_cors",
    "flask_socketio",
    "customtkinter",
    "playwright",
    "loguru",
    "pydantic",
    "aiohttp",
    "httpx",
    "websockets",
    "cryptography",
    "numpy",
    "pandas",
]

def check_environment():
    """Проверка окружения"""
    print("🔍 Проверка окружения...")
    
    # Проверка Python
    if sys.version_info < (3, 9):
        print("❌ Требуется Python 3.9+")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Проверка PyInstaller
    try:
        import PyInstaller
        print(f"✅ PyInstaller {PyInstaller.__version__}")
    except ImportError:
        print("❌ PyInstaller не установлен")
        print("   Установите: pip install pyinstaller")
        return False
    
    return True

def create_spec_file():
    """Создание .spec файла для PyInstaller"""
    print("📝 Создание .spec файла...")
    
    # Собираем все hidden imports
    hidden_imports_str = ",\n        ".join([f"'{h}'" for h in HIDDEN_IMPORTS])
    
    # Собираем все data файлы
    data_files_str = ""
    for data_file in DATA_FILES:
        src = PROJECT_ROOT / data_file
        if src.exists():
            data_files_str += f"        ('{data_file}', '{data_file}'),\n"
    
    # Собираем backend модули
    backend_modules_str = ""
    for module in BACKEND_MODULES:
        src = PROJECT_ROOT / module
        if src.exists():
            backend_modules_str += f"        '{module.replace('/', '.').replace('.py', '')}',\n"
    
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-
"""
GHOST IMPERIUM v1.0 - PyInstaller Spec File
"""

import sys
from pathlib import Path

block_cipher = None

# Main script
main_script = 'premium_ui.py'

# Analysis
a = Analysis(
    [main_script],
    pathex=[str(Path('.').absolute())],
    binaries=[],
    datas=[
        {data_files_str}
    ],
    hiddenimports=[
        {hidden_imports_str}
        {backend_modules_str}
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# PYZ
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# EXE
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='GHOST_IMPERIUM_PRO',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # Set to False for windowed app
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='gui/icon.ico' if Path('gui/icon.ico').exists() else None,
)
'''
    
    spec_file = PROJECT_ROOT / "ghost_imperium.spec"
    with open(spec_file, "w", encoding="utf-8") as f:
        f.write(spec_content)
    
    print(f"✅ Создан {spec_file}")
    return spec_file

def build_executable(spec_file):
    """Сборка исполняемого файла"""
    print("🔨 Сборка исполняемого файла...")
    
    # Очистка предыдущих сборок
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    
    # Команда PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--noconfirm",
        str(spec_file)
    ]
    
    print(f"Выполняю: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Сборка завершена успешно!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка сборки:")
        print(e.stderr)
        return False

def create_installer_script():
    """Создание NSIS скрипта для установщика"""
    print("📦 Создание скрипта установщика...")
    
    nsis_script = '''
!include "MUI2.nsh"

Name "GHOST IMPERIUM PRO"
OutFile "GHOST_IMPERIUM_PRO_Installer.exe"
InstallDir "$PROGRAMFILES\\GHOST_IMPERIUM"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "Russian"

Section "Install"
    SetOutPath "$INSTDIR"
    
    # Копируем файлы
    File /r "dist\\GHOST_IMPERIUM_PRO\\*.*"
    
    # Создаем ярлыки
    CreateDirectory "$SMPROGRAMS\\GHOST IMPERIUM"
    CreateShortCut "$SMPROGRAMS\\GHOST IMPERIUM\\GHOST IMPERIUM PRO.lnk" "$INSTDIR\\GHOST_IMPERIUM_PRO.exe"
    CreateShortCut "$DESKTOP\\GHOST IMPERIUM PRO.lnk" "$INSTDIR\\GHOST_IMPERIUM_PRO.exe"
    
    # Записываем в реестр
    WriteRegStr HKLM "Software\\GHOST_IMPERIUM" "Install_Dir" "$INSTDIR"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\GHOST_IMPERIUM" "DisplayName" "GHOST IMPERIUM PRO"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\GHOST_IMPERIUM" "UninstallString" '"$INSTDIR\\uninstall.exe"'
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\GHOST_IMPERIUM" "NoModify" 1
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\GHOST_IMPERIUM" "NoRepair" 1
    
    # Создаем uninstaller
    WriteUninstaller "$INSTDIR\\uninstall.exe"
SectionEnd

Section "Uninstall"
    # Удаляем файлы
    RMDir /r "$INSTDIR"
    
    # Удаляем ярлыки
    RMDir /r "$SMPROGRAMS\\GHOST IMPERIUM"
    Delete "$DESKTOP\\GHOST IMPERIUM PRO.lnk"
    
    # Удаляем из реестра
    DeleteRegKey HKLM "Software\\GHOST_IMPERIUM"
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\GHOST_IMPERIUM"
SectionEnd
'''
    
    nsis_file = PROJECT_ROOT / "installer.nsi"
    with open(nsis_file, "w", encoding="utf-8") as f:
        f.write(nsis_script)
    
    print(f"✅ Создан {nsis_file}")
    return nsis_file

def create_quick_start():
    """Создание быстрого запуска"""
    print("🚀 Создание скрипта быстрого запуска...")
    
    bat_content = '''@echo off
echo.
echo ============================================================
echo 👻 GHOST IMPERIUM PRO - Quick Start
echo ============================================================
echo.

REM Check if EXE exists
if exist "dist\\GHOST_IMPERIUM_PRO\\GHOST_IMPERIUM_PRO.exe" (
    echo ✅ Starting GHOST IMPERIUM PRO...
    start "" "dist\\GHOST_IMPERIUM_PRO\\GHOST_IMPERIUM_PRO.exe"
) else (
    echo ❌ EXE not found! Run build_exe.py first
    echo.
    echo Building now...
    python build_exe.py
    if exist "dist\\GHOST_IMPERIUM_PRO\\GHOST_IMPERIUM_PRO.exe" (
        echo ✅ Build complete! Starting...
        start "" "dist\\GHOST_IMPERIUM_PRO\\GHOST_IMPERIUM_PRO.exe"
    ) else (
        echo ❌ Build failed. Check errors above.
    )
)

pause
'''
    
    bat_file = PROJECT_ROOT / "START.bat"
    with open(bat_file, "w", encoding="utf-8") as f:
        f.write(bat_content)
    
    print(f"✅ Создан {bat_file}")
    return bat_file

def main():
    """Главная функция"""
    print("=" * 60)
    print("👻 GHOST IMPERIUM v1.0 - EXE Builder")
    print("=" * 60)
    print()
    
    # Проверка окружения
    if not check_environment():
        print("\n❌ Проверка окружения не пройдена!")
        return 1
    
    print()
    
    # Создание .spec файла
    spec_file = create_spec_file()
    
    # Сборка EXE
    if not build_executable(spec_file):
        print("\n❌ Сборка не удалась!")
        return 1
    
    print()
    
    # Создание установщика
    create_installer_script()
    
    # Создание быстрого запуска
    create_quick_start()
    
    print()
    print("=" * 60)
    print("✅ СБОРКА ЗАВЕРШЕНА!")
    print("=" * 60)
    print()
    print("📁 Результаты:")
    print(f"   - EXE файл: dist/GHOST_IMPERIUM_PRO/GHOST_IMPERIUM_PRO.exe")
    print(f"   - Установщик: installer.nsi (требует NSIS)")
    print(f"   - Быстрый запуск: START.bat")
    print()
    print("🚀 Для запуска:")
    print("   - Дважды кликните на START.bat")
    print("   - Или запустите dist/GHOST_IMPERIUM_PRO/GHOST_IMPERIUM_PRO.exe")
    print()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())