from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

hostName = "localhost"
serverPort = 8080


class MyServer(BaseHTTPRequestHandler):
    """Веб-сервер для обработки GET и POST запросов"""

    def __read_html_file(self, filename: str) -> str:
        """Чтение HTML-файла с использованием контекстного менеджера"""
        try:
            with open(f'pages/{filename}', 'r', encoding='utf-8') as file:
                return file.read()
        except FileNotFoundError:
            return "<h1>404 - Page not found</h1>"

    def __send_html_response(self, html_content: str, status_code: int = 200):
        """Отправка HTML-ответа с Content-Type: text/html"""
        self.send_response(status_code)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(bytes(html_content, "utf-8"))

    def do_GET(self):
        """Обработка GET-запросов - возвращает страницу 'Контакты' """
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        if path == "/" or path == "/index.html" or path == "/contacts":
            content = self.__read_html_file('contacts.html')
            self.__send_html_response(content)
        else:
            content = self.__read_html_file('404.html')
            self.__send_html_response(content, 404)

    def do_POST(self):
        """Обработка POST-запросов - вывод данных в консоль"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        if path == "/contacts":
            # Получаем длину содержимого
            content_length = int(self.headers.get('Content-Length', 0))
            # Читаем данные POST-запроса
            post_data = self.rfile.read(content_length).decode('utf-8')
            parsed_data = parse_qs(post_data)

            print("\n" + "="*50)
            print("ПОЛУЧЕН POST-ЗАПРОС НА /contacts")
            print("="*50)
            for key, value in parsed_data.items():
                print(f"  {key}: {value[0]}")
            print("="*50 + "\n")

            # Отправляем страницу с подтверждением
            name = parsed_data.get('name', [''])[0]
            success_html = f"""
            <!DOCTYPE html>
            <html lang="ru">
            <head>
                <meta charset="UTF-8">
                <title>Сообщение отправлено</title>
                <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
                <style>
                    body {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        min-height: 100vh;
                        display: flex;
                        align-items: center;
                    }}
                    .success-card {{
                        background: white;
                        border-radius: 15px;
                        padding: 40px;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="row justify-content-center">
                        <div class="col-md-6">
                            <div class="success-card">
                                <h2 class="mb-3">Спасибо, {name}!</h2>
                                <p class="text-muted mb-4">Ваше сообщение успешно отправлено.</p>
                                <a href="/contacts" class="btn btn-primary">Вернуться</a>
                            </div>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            self.__send_html_response(success_html)
        else:
            content = self.__read_html_file('404.html')
            self.__send_html_response(content, 404)


if __name__ == "__main__":
    webServer = HTTPServer((hostName, serverPort), MyServer)
    print(f"Сервер запущен: http://{hostName}:{serverPort}")
    print(f"Откройте в браузере: http://{hostName}:{serverPort}")
    print("\nДоступные страницы:")
    print("   - http://localhost:8080/         -> Контакты")
    print("   - http://localhost:8080/contacts -> Контакты")
    print("   - Любой другой URL -> 404")
    print("\nНажмите Ctrl+C для остановки сервера\n")

    try:
        webServer.serve_forever()
    except KeyboardInterrupt:
        print("\n\nСервер остановлен")

    webServer.server_close()
    print("Сервер успешно остановлен")
