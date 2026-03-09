FROM python:3.11-slim

WORKDIR /app

# Устанавливаем зависимости
RUN pip install --no-cache-dir flask flask-cors

# Копируем все файлы
COPY . .

# Инициализируем базу данных
RUN python init_db.py

# Открываем порт
EXPOSE 8080

# Запускаем API и раздачу статики
CMD ["python", "app.py"]
