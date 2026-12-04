# ============================================
# Dockerfile для Django-приложения LMS-платформы
# Dockerfile for Django LMS platform application
# ============================================

# Базовый образ с Python 3.12
# Base image with Python 3.12
FROM python:3.12-slim

# Предотвращение создания .pyc файлов и буферизации вывода
# Prevent creation of .pyc files and output buffering
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Рабочая директория внутри контейнера
# Working directory inside the container
WORKDIR /app

# Установка системных зависимостей для psycopg2 и работы с изображениями
# Install system dependencies for psycopg2 and image processing
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Обновление pip
# Upgrade pip
RUN pip install --upgrade pip

# Копирование и установка зависимостей Python
# Copy and install Python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода проекта
# Copy the project source code
COPY . /app/

# Сбор статических файлов (опционально, для production)
# Collect static files (optional, for production)
RUN python manage.py collectstatic --noinput || true

# Открываемый порт
# Exposed port
EXPOSE 8000

# Команда по умолчанию — запуск dev-сервера
# Default command — run dev server
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
