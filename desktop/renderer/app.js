/**
 * Renderer Process Logic
 * Управление интерфейсом и взаимодействие с backend
 */

// Состояние приложения
const state = {
    isRunning: false,
    forks: [],
    stats: {
        total: 0,
        profitable: 0,
        avgProfit: 0
    },
    logs: []
};

// DOM элементы
const elements = {
    status: document.getElementById('status'),
    forksCount: document.getElementById('forks-count'),
    startBtn: document.getElementById('start-btn'),
    stopBtn: document.getElementById('stop-btn'),
    totalForks: document.getElementById('total-forks'),
    profitableForks: document.getElementById('profitable-forks'),
    avgProfit: document.getElementById('avg-profit'),
    liveForksCount: document.getElementById('live-forks-count'),
    prematchForksCount: document.getElementById('prematch-forks-count'),
    bestForkProfit: document.getElementById('best-fork-profit'),
    bookmakersCount: document.getElementById('bookmakers-count'),
    forksTbody: document.getElementById('forks-tbody'),
    forksList: document.getElementById('forks-list'),
    logsContainer: document.getElementById('logs-container'),
    navBtns: document.querySelectorAll('.nav-btn'),
    views: document.querySelectorAll('.view')
};

// Инициализация
function init() {
    setupEventListeners();
    setupIpcListeners();
    updateUI();
    addLog('INFO', 'Приложение запущено');
}

// Event listeners
function setupEventListeners() {
    // Кнопки управления
    elements.startBtn.addEventListener('click', startScanner);
    elements.stopBtn.addEventListener('click', stopScanner);

    // Навигация
    elements.navBtns.forEach(btn => {
        btn.addEventListener('click', () => switchView(btn.dataset.view));
    });

    // Фильтры
    document.getElementById('sport-filter')?.addEventListener('change', filterForks);
    document.getElementById('market-filter')?.addEventListener('change', filterForks);
    document.getElementById('min-profit')?.addEventListener('input', filterForks);
    document.getElementById('live-only')?.addEventListener('change', filterForks);

    // Сохранение настроек
    document.getElementById('save-settings')?.addEventListener('click', saveSettings);

    // Логи
    document.getElementById('clear-logs')?.addEventListener('click', clearLogs);
    document.getElementById('log-level')?.addEventListener('change', filterLogs);
}

// IPC слушатели
function setupIpcListeners() {
    window.electronAPI?.onPythonOutput((data) => {
        handlePythonOutput(data);
    });

    window.electronAPI?.onPythonError((data) => {
        addLog('ERROR', data);
    });

    window.electronAPI?.onPythonExited((code) => {
        state.isRunning = false;
        updateUI();
        addLog('WARNING', `Backend завершен с кодом: ${code}`);
    });
}

// Обработка вывода Python
function handlePythonOutput(data) {
    const line = data.trim();

    // Парсинг логов
    const logMatch = line.match(/\d{2}:\d{2}:\d{2}\s*\|\s*(\w+)\s*\|/);
    if (logMatch) {
        const level = logMatch[1];
        addLog(level, line);
    }

    // Парсинг вилок (пример)
    if (line.includes('НАЙДЕНО ВИЛОК')) {
        const countMatch = line.match(/НАЙДЕНО ВИЛОК:\s*(\d+)/);
        if (countMatch) {
            const count = parseInt(countMatch[1]);
            state.stats.total = count;
            updateStats();
        }
    }

    // Парсинг доходности
    const profitMatch = line.match(/Доходность:\s*([\d.]+)%/);
    if (profitMatch) {
        const profit = parseFloat(profitMatch[1]);
        if (profit > state.stats.avgProfit) {
            state.stats.avgProfit = profit;
            elements.bestForkProfit.textContent = `${profit.toFixed(2)}%`;
        }
    }
}

// Управление сканером
async function startScanner() {
    try {
        const result = await window.electronAPI?.startScanner();
        if (result?.success) {
            state.isRunning = true;
            updateUI();
            addLog('INFO', 'Сканер запущен');
        }
    } catch (error) {
        addLog('ERROR', `Ошибка запуска: ${error.message}`);
    }
}

async function stopScanner() {
    try {
        const result = await window.electronAPI?.stopScanner();
        if (result?.success) {
            state.isRunning = false;
            updateUI();
            addLog('INFO', 'Сканер остановлен');
        }
    } catch (error) {
        addLog('ERROR', `Ошибка остановки: ${error.message}`);
    }
}

// Переключение видов
function switchView(viewName) {
    elements.navBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.view === viewName);
    });

    elements.views.forEach(view => {
        view.classList.toggle('active', view.id === `${viewName}-view`);
    });
}

// Обновление UI
function updateUI() {
    // Статус
    elements.status.textContent = state.isRunning ? 'Онлайн' : 'Офлайн';
    elements.status.className = `status ${state.isRunning ? 'status-online' : 'status-offline'}`;

    // Кнопки
    elements.startBtn.disabled = state.isRunning;
    elements.stopBtn.disabled = !state.isRunning;

    // Счетчики
    elements.forksCount.textContent = `Вилок: ${state.stats.total}`;
}

// Обновление статистики
function updateStats() {
    elements.totalForks.textContent = state.stats.total;
    elements.profitableForks.textContent = state.stats.profitable;
    elements.avgProfit.textContent = `${state.stats.avgProfit.toFixed(2)}%`;
}

// Добавление лога
function addLog(level, message) {
    const timestamp = new Date().toLocaleTimeString('ru-RU');
    const log = { timestamp, level, message };
    state.logs.push(log);

    const logEntry = document.createElement('div');
    logEntry.className = `log-entry log-${level.toLowerCase()}`;
    logEntry.innerHTML = `
        <span class="log-time">${timestamp}</span>
        <span class="log-level">${level}</span>
        <span class="log-message">${message}</span>
    `;

    elements.logsContainer.appendChild(logEntry);
    elements.logsContainer.scrollTop = elements.logsContainer.scrollHeight;

    // Ограничение количества логов
    if (state.logs.length > 1000) {
        state.logs.shift();
        elements.logsContainer.firstChild.remove();
    }
}

// Фильтрация вилок
function filterForks() {
    const sport = document.getElementById('sport-filter')?.value || 'all';
    const market = document.getElementById('market-filter')?.value || 'all';
    const minProfit = parseFloat(document.getElementById('min-profit')?.value || '0');
    const liveOnly = document.getElementById('live-only')?.checked || false;

    const filtered = state.forks.filter(fork => {
        if (sport !== 'all' && fork.sport !== sport) return false;
        if (market !== 'all' && fork.market_type !== market) return false;
        if (fork.total_profit < minProfit) return false;
        if (liveOnly && !fork.is_live) return false;
        return true;
    });

    renderForks(filtered);
}

// Рендер вилок
function renderForks(forks) {
    elements.forksList.innerHTML = '';

    if (forks.length === 0) {
        elements.forksList.innerHTML = '<div class="empty-state">Вилок не найдено</div>';
        return;
    }

    forks.forEach(fork => {
        const forkEl = document.createElement('div');
        forkEl.className = 'fork-item';
        forkEl.innerHTML = `
            <div class="fork-info">
                <div class="fork-teams">${fork.home_team} vs ${fork.away_team}</div>
                <div class="fork-details">
                    ${fork.league} • ${fork.market_type} • ${fork.is_live ? '🔴 Live' : 'Prematch'}
                </div>
            </div>
            <div class="fork-profit">${fork.total_profit.toFixed(2)}%</div>
            <div class="fork-actions">
                <button class="btn btn-small btn-primary" onclick="placeBet('${fork.id}')">
                    Сделать ставку
                </button>
            </div>
        `;
        elements.forksList.appendChild(forkEl);
    });
}

// Обновление таблицы последних вилок
function updateForksTable(forks) {
    if (!elements.forksTbody) return;

    elements.forksTbody.innerHTML = '';

    const recentForks = forks.slice(-5).reverse();

    if (recentForks.length === 0) {
        elements.forksTbody.innerHTML = `
            <tr class="empty-row">
                <td colspan="5">Вилок пока нет</td>
            </tr>
        `;
        return;
    }

    recentForks.forEach(fork => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${new Date().toLocaleTimeString()}</td>
            <td>${fork.home_team} vs ${fork.away_team}</td>
            <td>${fork.market_type}</td>
            <td style="color: var(--accent-green)">${fork.total_profit.toFixed(2)}%</td>
            <td>${fork.legs.map(l => l.bookmaker).join(', ')}</td>
        `;
        elements.forksTbody.appendChild(row);
    });
}

// Простановка ставки
async function placeBet(forkId) {
    const fork = state.forks.find(f => f.id === forkId);
    if (!fork) return;

    try {
        const result = await window.electronAPI?.placeBet(fork);
        if (result?.success) {
            addLog('INFO', `Ставка размещена: ${fork.home_team} vs ${fork.away_team}`);
        } else {
            addLog('ERROR', `Ошибка простановки: ${result?.error}`);
        }
    } catch (error) {
        addLog('ERROR', `Ошибка: ${error.message}`);
    }
}

// Сохранение настроек
function saveSettings() {
    const settings = {
        minProfitability: parseFloat(document.getElementById('min-profitability')?.value || '1.0'),
        updateInterval: parseFloat(document.getElementById('update-interval')?.value || '1.0'),
        maxOdds: parseFloat(document.getElementById('max-odds')?.value || '5.0'),
        bookmakers: {
            pinnacle: document.getElementById('bk-pinnacle')?.checked || false,
            marathon: document.getElementById('bk-marathon')?.checked || false,
            fonbet: document.getElementById('bk-fonbet')?.checked || false,
            olimp: document.getElementById('bk-olimp')?.checked || false
        },
        autoBet: document.getElementById('auto-bet')?.checked || false,
        antiDetect: document.getElementById('anti-detect')?.checked || false,
        mouseSimulation: document.getElementById('mouse-simulation')?.checked || false
    };

    // Отправка настроек в backend
    window.electronAPI?.placeBet({ type: 'settings', settings });

    addLog('INFO', 'Настройки сохранены');
}

// Очистка логов
function clearLogs() {
    state.logs = [];
    elements.logsContainer.innerHTML = '';
    addLog('INFO', 'Логи очищены');
}

// Фильтрация логов
function filterLogs() {
    const level = document.getElementById('log-level')?.value || 'all';
    const filteredLogs = level === 'all'
        ? state.logs
        : state.logs.filter(log => log.level === level);

    elements.logsContainer.innerHTML = '';
    filteredLogs.forEach(log => addLog(log.level, log.message));
}

// Запуск при загрузке
document.addEventListener('DOMContentLoaded', init);
