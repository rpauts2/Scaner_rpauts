"""
GHOST IMPERIUM GUI Launcher
Запуск графического интерфейса
"""
import webbrowser
import os
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import socket

class GUIHandler(SimpleHTTPRequestHandler):
    """Кастомный обработчик для GUI"""
    
    def do_GET(self):
        if self.path == '/':
            self.path = '/gui/app.html'
        return SimpleHTTPRequestHandler.do_GET(self)

def find_free_port():
    """Поиск свободного порта"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        s.listen(1)
        port = s.getsockname()[1]
    return port

def start_server(port):
    """Запуск веб-сервера"""
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    server = HTTPServer(('localhost', port), GUIHandler)
    print(f"🎨 GUI сервер запущен на http://localhost:{port}")
    print(f"📱 Открой в браузере: http://localhost:{port}")
    print(f"⏹️ Для остановки нажми Ctrl+C")
    
    server.serve_forever()

def main():
    """Запуск GUI"""
    print("\n" + "="*50)
    print("👻 GHOST IMPERIUM v1.0 - GUI Launcher")
    print("="*50 + "\n")
    
    # Поиск свободного порта
    port = find_free_port()
    
    # Запуск сервера в отдельном потоке
    server_thread = threading.Thread(target=start_server, args=(port,), daemon=True)
    server_thread.start()
    
    # Открытие браузера
    url = f"http://localhost:{port}"
    print(f"🌐 Открытие браузера: {url}")
    
    webbrowser.open(url)
    
    # Ожидание
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("\n\n🛑 GUI остановлен")
        sys.exit(0)

if __name__ == "__main__":
    main()
