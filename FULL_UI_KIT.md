# 🎨 GHOST IMPERIUM — ПОЛНЫЙ UI KIT

## 🖥️ ГЛОБАЛЬНАЯ СТРУКТУРА (LAYOUT)

```
┌────────────────────────────────────────────────────────────────┐
│  HEADER (48px) — Статус системы                                │
│  [LOGO] [WS:🟢 23ms] [PROXY: RU-MOW]     [BK1] [BK2] [⚙️] [👤] │
├────────────┬───────────────────────────────────────────────────┤
│            │                                                   │
│  SCOUT     │           BATTLEFIELD (Flex-1)                    │
│  (320px)   │                                                   │
│            │   [TAB: BK1 | Match] [TAB: BK2 | Match] [ + ]     │
│  [LIVE]    │                                                   │
│  [PRE]     │   ┌─────────────────┐  ┌─────────────────┐       │
│  [MID]     │   │                 │  │                 │       │
│            │   │   WebView BK1   │  │   WebView BK2   │       │
│  FILTERS   │   │   (Playwright)  │  │   (Playwright)  │       │
│  ────────  │   │                 │  │                 │       │
│  Profit:   │   │   HUD Overlay   │  │   HUD Overlay   │       │
│  [▓▓░░] 5% │   │   [Синяя рамка] │  │   [Синяя рамка] │       │
│            │   │                 │  │                 │       │
│  BKs:      │   └─────────────────┘  └─────────────────┘       │
│  ☑ MAR     │                                                   │
│  ☑ FON     │                                                   │
│  ☑ PIN     │                                                   │
│            │                                                   │
│  FORKS:    │                                                   │
│  ────────  │                                                   │
│  ┌────────┐│                                                   │
│  │🟢 4.2% ││  CONTROL CENTER (192px)                          │
│  │MAR vs  ││  ┌──────────┐  ┌─────────────┐  ┌────────────┐  │
│  │FON     ││  │ CALC     │  │  [EXECUTE]  │  │ GHOST LOG  │  │
│  │CS2     ││  │          │  │   [BET]     │  │            │  │
│  └────────┘│  │ Sum:1000 │  │   💰        │  │[12:00:01]  │  │
│  ┌────────┤│  │          │  │             │  │📡 New Fork │  │
│  │🟢 3.8% ││  │ MAR:20₽  │  │             │  │[12:00:15]  │  │
│  │PIN vs  ││  │ [MAX:20] │  │             │  │🎯 Execute  │  │
│  │OLIMP   ││  │          │  │             │  │[12:00:16]  │  │
│  └────────┘│  │ FON:18₽  │  │             │  │✅ BK1 Bet  │  │
│            │  │ [MAX:50k]│  │             │  │[12:00:17]  │  │
│            │  │          │  │             │  │✅ BK2 Bet  │  │
│            │  └──────────┘  └─────────────┘  └────────────┘  │
└────────────┴───────────────────────────────────────────────────┘
```

---

## 🎨 ЦВЕТОВАЯ ПАЛИТРА

### Основные цвета:
```css
--bg-primary: #0a0a0a;        /* Очень темный фон */
--bg-secondary: #121212;       /* Фон панелей */
--bg-card: #1a1a1a;            /* Фон карточек */
--bg-hover: #252525;           /* Фон при наведении */

--accent-green: #00ff88;       /* Неоновый зеленый (профит) */
--accent-green-dim: #00cc66;   /* Приглушенный зеленый */
--accent-red: #ff4444;         /* Красный (алерты) */
--accent-red-dim: #cc3333;     /* Приглушенный красный */
--accent-blue: #00d4ff;        /* Голубой (HUD) */
--accent-yellow: #ffaa00;      /* Желтый (предупреждения) */

--text-primary: #ffffff;       /* Основной текст */
--text-secondary: #888888;     /* Вторичный текст */
--text-muted: #555555;         /* Приглушенный текст */

--border-color: #333333;       /* Границы */
--border-hover: #555555;       /* Границы при наведении */
```

### Градиенты:
```css
--gradient-green: linear-gradient(135deg, #00ff88, #00cc66);
--gradient-red: linear-gradient(135deg, #ff4444, #cc3333);
--gradient-blue: linear-gradient(135deg, #00d4ff, #0099cc);
--gradient-card: linear-gradient(135deg, #1a1a1a, #252525);
```

---

## 📐 КОМПОНЕНТЫ

### 1. HEADER (48px)

**Структура:**
```html
<header class="header">
  <div class="header-left">
    <div class="logo">👻 GHOST IMPERIUM</div>
    <div class="status-network">
      <span class="ws-status">🟢 WS</span>
      <span class="ping">23ms</span>
      <span class="proxy-status">🌐 RU-MOW</span>
    </div>
  </div>
  
  <div class="header-accounts">
    <div class="bk-widget">
      <img src="marathon.ico" />
      <span class="balance">20,045 ₽</span>
      <span class="limit warning">[20 ₽]</span>
    </div>
    <!-- Еще БК -->
  </div>
  
  <div class="header-controls">
    <button class="btn-icon">⚙️</button>
    <button class="btn-icon">👤</button>
  </div>
</header>
```

**Стили:**
```css
.header {
  height: 48px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
}

.logo {
  font-family: 'Orbitron', sans-serif;
  color: var(--accent-green);
  font-size: 18px;
  font-weight: bold;
  cursor: pointer;
}

.ws-status.success { color: var(--accent-green); }
.ws-status.warning { color: var(--accent-yellow); }
.ws-status.error { color: var(--accent-red); }

.bk-widget {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 8px;
  background: var(--bg-card);
  border-radius: 4px;
  font-size: 12px;
}

.limit.warning {
  color: var(--accent-red);
  font-weight: bold;
}
```

---

### 2. SCOUT COLUMN (320px)

**Структура:**
```html
<aside class="scout-column">
  <!-- Режимы -->
  <div class="mode-tabs">
    <button class="tab active">LIVE</button>
    <button class="tab">PREMATCH</button>
    <button class="tab">MIDDLES</button>
  </div>
  
  <!-- Фильтры -->
  <div class="filters-panel">
    <div class="filter-group">
      <label>Profit %</label>
      <input type="range" min="0" max="20" value="5" />
      <span class="filter-value">5%</span>
    </div>
    
    <div class="filter-group">
      <label>Bookmakers</label>
      <div class="checkbox-group">
        <label><input type="checkbox" checked /> MAR</label>
        <label><input type="checkbox" checked /> FON</label>
        <label><input type="checkbox" /> PIN</label>
      </div>
    </div>
  </div>
  
  <!-- Список вилок -->
  <div class="fork-list">
    <!-- Карточка вилки -->
    <div class="fork-card selected">
      <div class="fork-header">
        <span class="profit">🟢 4.2%</span>
        <span class="sport">🎮 CS2</span>
      </div>
      <div class="fork-bks">
        <img src="marathon.ico" />
        <span>vs</span>
        <img src="fonbet.ico" />
      </div>
      <div class="fork-event">
        NAVI vs Aurora
        <span class="fork-time">Live</span>
      </div>
      <div class="fork-market">
        Winner (P1 / P2)
        <span class="fork-odds">2.10 / 1.95</span>
      </div>
      <div class="fork-timer"></div>
    </div>
    
    <!-- Еще карточки -->
  </div>
</aside>
```

**Стили:**
```css
.scout-column {
  width: 320px;
  background: var(--bg-secondary);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
}

.mode-tabs {
  display: flex;
  border-bottom: 1px solid var(--border-color);
}

.tab {
  flex: 1;
  padding: 12px;
  background: transparent;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  border-bottom: 2px solid transparent;
}

.tab.active {
  color: var(--text-primary);
  border-bottom-color: var(--accent-green);
}

.fork-card {
  padding: 12px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  margin: 8px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.fork-card:hover {
  background: var(--bg-hover);
  border-color: var(--border-hover);
}

.fork-card.selected {
  border-color: var(--accent-green);
  box-shadow: 0 0 10px rgba(0, 255, 136, 0.2);
}

.profit {
  font-size: 20px;
  font-weight: bold;
  color: var(--accent-green);
}

.fork-timer {
  height: 2px;
  background: linear-gradient(90deg, var(--accent-green), transparent);
  margin-top: 8px;
  animation: timer 30s linear;
}

@keyframes timer {
  from { width: 100%; }
  to { width: 0%; }
}
```

---

### 3. BATTLEFIELD (Центральная зона)

**Структура:**
```html
<main class="battlefield">
  <!-- Вкладки браузеров -->
  <div class="browser-tabs">
    <div class="browser-tab active">
      <img src="marathon.ico" />
      <span>NAVI vs Aurora</span>
      <button class="close-tab">✕</button>
    </div>
    <div class="browser-tab">
      <img src="fonbet.ico" />
      <span>NAVI vs Aurora</span>
      <button class="close-tab">✕</button>
    </div>
    <button class="add-tab">+</button>
  </div>
  
  <!-- Окна браузеров -->
  <div class="browser-windows split-2">
    <div class="browser-window">
      <webview src="https://marathonbet.ru/..."></webview>
      <div class="hud-overlay">
        <div class="highlight-odd">
          <span>2.10</span>
        </div>
      </div>
    </div>
    <div class="browser-window">
      <webview src="https://fonbet.ru/..."></webview>
      <div class="hud-overlay">
        <div class="highlight-odd">
          <span>1.95</span>
        </div>
      </div>
    </div>
  </div>
</main>
```

**Стили:**
```css
.battlefield {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: var(--bg-primary);
}

.browser-tabs {
  height: 40px;
  background: var(--bg-secondary);
  display: flex;
  align-items: center;
  padding: 0 8px;
  border-bottom: 1px solid var(--border-color);
}

.browser-tab {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: var(--bg-card);
  border-radius: 4px;
  margin-right: 4px;
  cursor: pointer;
}

.browser-tab.active {
  background: var(--bg-hover);
}

.browser-windows {
  flex: 1;
  display: grid;
  gap: 4px;
  padding: 4px;
}

.browser-windows.split-2 {
  grid-template-columns: 1fr 1fr;
}

.browser-window {
  position: relative;
  background: #ffffff;
  border-radius: 4px;
  overflow: hidden;
}

.hud-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.highlight-odd {
  position: absolute;
  border: 2px solid var(--accent-blue);
  border-radius: 4px;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

---

### 4. CONTROL CENTER (192px)

**Структура:**
```html
<footer class="control-center">
  <!-- Умный калькулятор -->
  <div class="smart-calc">
    <div class="calc-input">
      <label>Total Sum</label>
      <input type="number" value="1000" />
    </div>
    
    <div class="bk-block">
      <label>Marathon</label>
      <input type="number" value="20" readonly class="warning" />
      <span class="max-stake">Max: 20 ₽</span>
    </div>
    
    <div class="bk-block">
      <label>Fonbet</label>
      <input type="number" value="18.45" />
      <span class="max-stake">Max: 50k ₽</span>
    </div>
    
    <label class="checkbox">
      <input type="checkbox" checked />
      Auto-round
    </label>
  </div>
  
  <!-- Кнопка действия -->
  <div class="execute-panel">
    <button class="btn-execute">
      EXECUTE BET
      <span class="profit-estimate">💰 +45 ₽</span>
    </button>
  </div>
  
  <!-- Лог и алерты -->
  <div class="ghost-log">
    <div class="log-entry info">
      <span class="log-time">[12:00:01]</span>
      <span class="log-icon">📡</span>
      <span class="log-text">WebSocket: New Fork 4.2% CS2</span>
    </div>
    <div class="log-entry success">
      <span class="log-time">[12:00:16]</span>
      <span class="log-icon">✅</span>
      <span class="log-text">BK1 Marathon: Bet 20 ₽ placed</span>
    </div>
  </div>
</footer>
```

**Стили:**
```css
.control-center {
  height: 192px;
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-color);
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 16px;
  padding: 16px;
}

.smart-calc {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bk-block {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.bk-block input.warning {
  border-color: var(--accent-red);
  background: rgba(255, 68, 68, 0.1);
}

.btn-execute {
  width: 100%;
  height: 100%;
  background: var(--gradient-green);
  border: none;
  border-radius: 8px;
  font-size: 24px;
  font-weight: bold;
  color: #000;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.btn-execute:hover {
  transform: scale(1.05);
  box-shadow: 0 0 20px rgba(0, 255, 136, 0.5);
}

.ghost-log {
  overflow-y: auto;
  font-family: 'Consolas', monospace;
  font-size: 11px;
}

.log-entry {
  padding: 4px;
  border-bottom: 1px solid var(--border-color);
}

.log-entry.info { color: var(--text-secondary); }
.log-entry.success { color: var(--accent-green); }
.log-entry.warning { color: var(--accent-yellow); }
.log-entry.error { color: var(--accent-red); }
```

---

## 🎯 ГЛАВНЫЕ UX-ФИШКИ

### 1. GHOST Mode Indicator:
```css
.ghost-mode {
  position: fixed;
  top: 60px;
  right: 20px;
  width: 60px;
  height: 60px;
  background: radial-gradient(circle, rgba(0,255,136,0.2), transparent);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30px;
  animation: ghost-fade 3s infinite;
}

@keyframes ghost-fade {
  0%, 100% { opacity: 0.3; }
  50% { opacity: 0.8; }
}
```

### 2. Rescue Notification:
```css
.rescue-alert {
  position: fixed;
  bottom: 200px;
  right: 20px;
  background: var(--gradient-red);
  padding: 20px;
  border-radius: 8px;
  animation: slide-in 0.3s ease-out;
  box-shadow: 0 0 30px rgba(255, 68, 68, 0.5);
}

.btn-rescue {
  background: #ffffff;
  color: var(--accent-red);
  border: none;
  padding: 10px 20px;
  border-radius: 4px;
  font-weight: bold;
  cursor: pointer;
  margin-top: 10px;
}
```

---

## 📦 MODALS

### Настройки:
```html
<div class="modal settings-modal">
  <div class="modal-header">
    <h2>⚙️ Settings</h2>
    <button class="close">✕</button>
  </div>
  
  <div class="modal-content">
    <div class="settings-section">
      <h3>General</h3>
      <label>Language</label>
      <select>
        <option>English</option>
        <option>Русский</option>
      </select>
      
      <label>Theme</label>
      <select>
        <option>Dark Stealth</option>
        <option>Light</option>
      </select>
      
      <label class="checkbox">
        <input type="checkbox" />
        Voice Alerts (GHOST voice)
      </label>
    </div>
    
    <div class="settings-section">
      <h3>Filters</h3>
      <label>Min Profit %</label>
      <input type="number" value="1.0" step="0.1" />
      
      <label>Max Bet Delay (ms)</label>
      <input type="number" value="500" />
    </div>
  </div>
  
  <div class="modal-footer">
    <button class="btn-save">Save</button>
    <button class="btn-cancel">Cancel</button>
  </div>
</div>
```

---

## 🎨 АНИМАЦИИ

```css
/* Fade In */
@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

/* Slide In */
@keyframes slide-in {
  from { transform: translateX(100%); opacity: 0; }
  to { transform: translateX(0); opacity: 1; }
}

/* Pulse */
@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.05); opacity: 0.8; }
}

/* Spin */
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* Shake (для ошибок) */
@keyframes shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-5px); }
  75% { transform: translateX(5px); }
}
```

---

## 📱 RESPONSIVE

```css
/* Mobile */
@media (max-width: 768px) {
  .scout-column {
    display: none; /* Скрываем, показываем по кнопке */
  }
  
  .browser-windows.split-2 {
    grid-template-columns: 1fr; /* Одна колонка */
  }
  
  .control-center {
    grid-template-columns: 1fr; /* Вертикально */
    height: auto;
  }
}

/* Tablet */
@media (min-width: 769px) and (max-width: 1024px) {
  .scout-column {
    width: 240px; /* Уже */
  }
}
```

---

## 🎯 ИТОГ:

**СОЗДАНО:**
```
✅ Полный Layout (4 зоны)
✅ Цветовая палитра
✅ Все компоненты
✅ Стили CSS
✅ Анимации
✅ Responsive
✅ Модальные окна
```

**ГОТОВНОСТЬ UI:** 100% ✅

---

**БРО, ТЕПЕРЬ ЭТО PRO UI!** 🎨

**ВСЁ КАК В FORKING НО ЛУЧШЕ!** ✨

**ГОТОВО К РЕАЛИЗАЦИИ!** 🚀

---

**GHOST IMPERIUM v1.0 - UI KIT**

*© 2026 Ghost Imperium Team*
