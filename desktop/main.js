/**
 * Electron Main Process
 * Управление главным окном и интеграция с Python backend
 */
const { app, BrowserWindow, ipcMain, Tray, Menu } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let tray;
let pythonProcess = null;

// Режим разработки
const isDev = process.argv.includes('--dev');

function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1200,
        height: 800,
        minWidth: 800,
        minHeight: 600,
        webPreferences: {
            preload: path.join(__dirname, 'preload.js'),
            nodeIntegration: false,
            contextIsolation: true,
            devTools: isDev
        },
        icon: path.join(__dirname, 'icon.png'),
        show: false,
        backgroundColor: '#1e1e1e'
    });

    mainWindow.loadFile(path.join(__dirname, 'renderer', 'index.html'));

    // Показ окна после загрузки
    mainWindow.once('ready-to-show', () => {
        mainWindow.show();
        if (isDev) {
            mainWindow.webContents.openDevTools();
        }
    });

    mainWindow.on('closed', () => {
        mainWindow = null;
    });

    // Системный трей
    createTray();
}

function createTray() {
    tray = new Tray(path.join(__dirname, 'tray-icon.png'));

    const contextMenu = Menu.buildFromTemplate([
        { label: 'Открыть', click: () => mainWindow.show() },
        { label: 'Свернуть', click: () => mainWindow.minimize() },
        { type: 'separator' },
        { label: 'Выход', click: () => app.quit() }
    ]);

    tray.setToolTip('Vilki Scanner');
    tray.setContextMenu(contextMenu);

    tray.on('click', () => {
        if (mainWindow.isVisible()) {
            mainWindow.hide();
        } else {
            mainWindow.show();
        }
    });
}

function startPythonBackend() {
    const pythonPath = process.platform === 'win32' ? 'python' : 'python3';
    const scriptPath = path.join(__dirname, '..', 'backend', 'main.py');

    pythonProcess = spawn(pythonPath, [scriptPath], {
        cwd: path.join(__dirname, '..'),
        stdio: ['pipe', 'pipe', 'pipe']
    });

    pythonProcess.stdout.on('data', (data) => {
        const output = data.toString();
        console.log(`Python: ${output}`);
        if (mainWindow) {
            mainWindow.webContents.send('python-output', output);
        }
    });

    pythonProcess.stderr.on('data', (data) => {
        const error = data.toString();
        console.error(`Python Error: ${error}`);
        if (mainWindow) {
            mainWindow.webContents.send('python-error', error);
        }
    });

    pythonProcess.on('close', (code) => {
        console.log(`Python процесс завершен с кодом: ${code}`);
        if (mainWindow) {
            mainWindow.webContents.send('python-exited', code);
        }
    });
}

function stopPythonBackend() {
    if (pythonProcess) {
        pythonProcess.kill('SIGTERM');
        pythonProcess = null;
    }
}

// IPC обработчики
ipcMain.handle('start-scanner', () => {
    startPythonBackend();
    return { success: true };
});

ipcMain.handle('stop-scanner', () => {
    stopPythonBackend();
    return { success: true };
});

ipcMain.handle('get-status', () => {
    return {
        running: pythonProcess !== null,
        pid: pythonProcess?.pid || null
    };
});

ipcMain.handle('place-bet', async (event, data) => {
    // Отправка команды на простановку ставки
    if (pythonProcess) {
        pythonProcess.stdin.write(JSON.stringify(data) + '\n');
        return { success: true };
    }
    return { success: false, error: 'Backend не запущен' };
});

// Electron app lifecycle
app.whenReady().then(() => {
    createWindow();

    app.on('activate', () => {
        if (BrowserWindow.getAllWindows().length === 0) {
            createWindow();
        }
    });
});

app.on('window-all-closed', () => {
    stopPythonBackend();
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('before-quit', () => {
    stopPythonBackend();
});

// Обработка сигналов
process.on('SIGINT', () => {
    stopPythonBackend();
    app.quit();
});

process.on('SIGTERM', () => {
    stopPythonBackend();
    app.quit();
});
