/**
 * Preload Script
 * Безопасный мост между renderer и main процессом
 */
const { contextBridge, ipcRenderer } = require('electron');

// API для renderer процесса
contextBridge.exposeInMainWorld('electronAPI', {
    // Управление сканером
    startScanner: () => ipcRenderer.invoke('start-scanner'),
    stopScanner: () => ipcRenderer.invoke('stop-scanner'),
    getStatus: () => ipcRenderer.invoke('get-status'),

    // Ставки
    placeBet: (data) => ipcRenderer.invoke('place-bet', data),

    // События от Python backend
    onPythonOutput: (callback) => {
        ipcRenderer.on('python-output', (event, data) => callback(data));
    },
    onPythonError: (callback) => {
        ipcRenderer.on('python-error', (event, data) => callback(data));
    },
    onPythonExited: (callback) => {
        ipcRenderer.on('python-exited', (event, code) => callback(code));
    },

    // Удаление слушателей
    removeListeners: () => {
        ipcRenderer.removeAllListeners('python-output');
        ipcRenderer.removeAllListeners('python-error');
        ipcRenderer.removeAllListeners('python-exited');
    }
});

// Версия Electron
contextBridge.exposeInMainWorld('versions', {
    node: () => process.versions.node,
    chrome: () => process.versions.chrome,
    electron: () => process.versions.electron
});
