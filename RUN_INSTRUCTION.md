# 🚀 ЗАПУСК GHOST IMPERIUM v1.0
## Пошаговая инструкция

---

## ⚡ БЫСТРЫЙ СТАРТ (3 минуты)

### Шаг 1: Установка зависимостей

**Windows:**
```bash
# Двойной клик на
install.bat
```

**Linux/Mac:**
```bash
chmod +x install.sh
./install.sh
```

### Шаг 2: Настройка (1 минута)

```bash
# Запуск мастера настройки
python setup.py
```

Или отредактируйте `config/settings.yaml` вручную.

### Шаг 3: Запуск

**Windows:**
```bash
# Двойной клик на
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

---

## 📋 ПОДРОБНАЯ ИНСТРУКЦИЯ

### 1. Установка Python

Скачайте и установите Python 3.10+ с официального сайта:
https://www.python.org/downloads/

При установке отметьте галочку "Add Python to PATH"

### 2. Установка системы

```bash
# Перейдите в папку с проектом
cd c:\Users\Administrator\Desktop\ai\вилки

# Запустите установку
install.bat
```

Установка займет 2-3 минуты:
- ✅ Создание виртуального окружения
- ✅ Установка зависимостей (≈1-2 мин)
- ✅ Установка браузеров Playwright (≈30 сек)
- ✅ Создание директорий

### 3. Настройка

#### Вариант А: Мастер настройки (рекомендуется)

```bash
python setup.py
```

Мастер спросит:
1. Бюджет для отыгрыша
2. Включить ли Telegram уведомления
3. Режим работы (Auto/Semi/Manual)

#### Вариант Б: Ручная настройка

Откройте `config/settings.yaml` и измените:

```yaml
# Telegram уведомления
notifications:
  telegram:
    enabled: true
    token: "123456:ABC-DEF..."  # Токен от @BotFather
    chat_id: "123456789"        # Ваш Chat ID

# Бюджет
bankroll:
  total_budget: 100000  # Ваш бюджет в рублях

# Режим работы
system:
  mode: "auto"  # auto, semi, manual
```

### 4. Запуск системы

```bash
# Windows
start.bat

# Linux/Mac
./start.sh
```

При первом запуске:
- ✅ Проверка конфигурации
- ✅ Инициализация базы данных
- ✅ Регистрация аккаунтов
- ✅ Запуск Telegram бота (если включен)

---

## 🎯 ПЕРВЫЕ ШАГИ ПОСЛЕ ЗАПУСКА

### 1. Проверка статуса

Если включен Telegram:
```
Отправьте боту: /status
```

Или посмотрите в консоль — там будут логи.

### 2. Добавление аккаунтов БК

В `config/settings.yaml` убедитесь что БК включены:

```yaml
bookmakers:
  marathon:
    enabled: true
    priority: 1
    
  fonbet:
    enabled: true
    priority: 2
```

### 3. Настройка профилей аккаунтов

Создайте файл `config/profiles/marathon_acc1.yaml`:

```yaml
account_id: "marathon_acc1"
bookmaker: "marathon"
username: "your_username"
password: "your_password"  # Зашифровано при хранении
proxy:
  enabled: false
  host: ""
  port: 0
```

### 4. Проверка работы

Через 5-10 минут после запуска:
- ✅ Система найдет первые вилки
- ✅ Разместит первые ставки (в Auto режиме)
- ✅ Присылка уведомлений в Telegram

---

## 🔧 НАСТРОЙКА TELEGRAM

### 1. Создание бота

1. Откройте @BotFather в Telegram
2. Отправьте `/newbot`
3. Введите имя бота (например: "Ghost Imperium Bot")
4. Введите username бота (например: "ghost_imperium_bot")
5. Скопируйте токен

### 2. Получение Chat ID

1. Откройте @userinfobot в Telegram
2. Нажмите Start
3. Скопируйте ваш ID

### 3. Настройка в системе

В `config/settings.yaml`:

```yaml
notifications:
  telegram:
    enabled: true
    token: "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
    chat_id: "123456789"
```

### 4. Проверка

Перезапустите систему и отправьте боту `/start`

---

## 📊 МОНИТОРИНГ РАБОТЫ

### Консоль

В консоли вы увидите:
```
12:30:45 | INFO     | Запуск цикла сканирования...
12:30:46 | INFO     | marathon: получено 145 событий
12:30:47 | INFO     | pinnacle: получено 203 события
12:30:48 | INFO     | 🎯 Найдена вилка: 2.34%
12:30:49 | INFO     | ✅ Ставка размещена
```

### Telegram

Бот будет присылать:
- ✅ Уведомления о вилках
- ✅ Отчеты о размещенных ставках
- ✅ Предупреждения о проблемах
- ✅ Дневные отчеты

### Dashboard

Откройте в браузере:
```
http://localhost:8501
```

---

## ⚠️ ВОЗМОЖНЫЕ ПРОБЛЕМЫ

### "Python не найден"

**Решение:**
1. Установите Python 3.10+
2. Добавьте Python в PATH
3. Перезапустите терминал

### "ModuleNotFoundError"

**Решение:**
```bash
# Переустановите зависимости
pip install -r requirements.txt --force-reinstall
```

### "Playwright не работает"

**Решение:**
```bash
# Переустановите браузеры
playwright install chromium
playwright install-deps chromium
```

### "Telegram бот не отвечает"

**Решение:**
1. Проверьте токен в `config/settings.yaml`
2. Проверьте Chat ID
3. Убедитесь что бот добавлен в контакты

### "Вилки не находятся"

**Решение:**
1. Проверьте что БК включены в конфиге
2. Проверьте подключение к интернету
3. Подождите 5-10 минут (система сканирует)

---

## 🆘 ПОДДЕРЖКА

### Логи

```bash
# Просмотр последних логов
tail -f data/logs/system.log

# Только ошибки
tail -f data/logs/errors.log
```

### Диагностика

```bash
# Проверка системы
python cli.py diagnose

# Проверка подключения к БК
python cli.py check-bookmakers

# Проверка балансов
python cli.py check-balances
```

### Сброс

```bash
# Сброс настроек
python cli.py reset-settings

# Полный сброс
python cli.py factory-reset
```

---

## ✅ ЧЕКЛИСТ УСПЕШНОГО ЗАПУСКА

- [ ] Python 3.10+ установлен
- [ ] Зависимости установлены (`install.bat`)
- [ ] Конфигурация настроена (`config/settings.yaml`)
- [ ] Telegram бот настроен (опционально)
- [ ] Система запущена (`start.bat`)
- [ ] Вилки находятся (подождите 5-10 мин)
- [ ] Ставки размещаются (в Auto режиме)
- [ ] Уведомления приходят (если включены)

---

## 🎯 СЛЕДУЮЩИЕ ШАГИ

1. **Первые 24 часа**: Мониторинг работы системы
2. **День 2-3**: Настройка оптимальных параметров
3. **День 4-7**: Масштабирование на больше аккаунтов
4. **Неделя 2+**: Оптимизация стратегий

---

**Удачи в арбитраже! 🎯💰**

*GHOST IMPERIUM v1.0 — "Невидимый Арбитражный Комбайн"*
