# -*- mode: python ; coding: utf-8 -*-
"""
GHOST IMPERIUM v1.0
PyInstaller Specification File
Создание standalone EXE файла
"""

import os
import sys
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# Название приложения
name = 'GHOST_IMPERIUM'

# Описание
description = 'GHOST IMPERIUM v1.0 - Профессиональный сканер вилок'

# Версия
version = '1.0.0'

# Путь к основному скрипту
script_path = os.path.join('backend', 'api_server.py')

# Исходные данные
datas = [
    # GUI файлы
    ('gui/', 'gui'),
    ('gui/app.html', 'gui'),
    ('gui/settings.html', 'gui'),
    
    # Конфигурация
    ('config/', 'config'),
    
    # Директория для данных (создается при запуске)
    # ('data/', 'data'),  # Не включаем, создается пользователем
]

# Скрытые импорты
hiddenimports = [
    # Flask и зависимости
    'flask',
    'flask_cors',
    'flask_socketio',
    'socketio',
    'engineio',
    'eventlet',
    'eventlet.wsgi',
    'eventlet.green',
    'eventlet.green.http',
    
    # Playwright
    'playwright',
    'playwright.async_api',
    'playwright.sync_api',
    
    # База данных
    'sqlite3',
    'redis',
    
    # Pydantic
    'pydantic',
    'pydantic_settings',
    'pydantic_core',
    
    # HTTP
    'httpx',
    'aiohttp',
    'aiohttp_socks',
    
    # Логирование
    'loguru',
    
    # YAML
    'yaml',
    
    # WebSocket
    'websockets',
    
    # JSON
    'orjson',
    
    # Математика
    'numpy',
    
    # Шифрование
    'base64',
    'hashlib',
    
    # Система
    'multiprocessing',
    'concurrent.futures',
    'asyncio',
    
    # Сбор всех подмодулей
    *collect_submodules('flask'),
    *collect_submodules('playwright'),
    *collect_submodules('pydantic'),
]

# Исключения
excludes = [
    'tkinter',
    'matplotlib',
    'scipy',
    'numpy.testing',
    'pytest',
    'unittest',
    'IPython',
    'jupyter',
]

# Бинарные файлы
binaries = [
    # Playwright браузеры (добавляются автоматически)
]

# Иконка приложения
icon = 'gui/icon.ico' if os.path.exists('gui/icon.ico') else None

# Настройки сборки
a = Analysis(
    [script_path],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# Создание PYZ архива
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# Создание EXE файла
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # False для GUI приложения, True для отладки
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon,
)

# Создание папки с приложением
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=name,
)

# Альтернатива - один файл
# exe = EXE(
#     pyz,
#     a.scripts,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     [],
#     name=name,
#     debug=False,
#     bootloader_ignore_signals=False,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     runtime_tmpdir=None,
#     console=False,
#     disable_windowed_traceback=False,
#     argv_emulation=False,
#     target_arch=None,
#     codesign_identity=None,
#     entitlements_file=None,
#     icon=icon,
# )
