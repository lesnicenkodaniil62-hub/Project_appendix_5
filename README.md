# LMS-платформа / LMS Platform

> Платформа для размещения и прохождения курсов, где каждый пользователь может публиковать свои полезные материалы и учебные курсы.
> A platform for hosting and taking courses, where every user can publish their own useful materials and educational courses.

📚 **Подробная документация / Detailed documentation**: [`docs/README.md`](docs/README.md)

---

## 🧩 Основные компоненты / Main Components

### 1. Веб-фреймворк, база данных и окружение / Web framework, database & environment
- **Django 6.1.1+** и **Django REST Framework 3.18.3** — основной веб-фреймворк и API.
- **PostgreSQL 18.4** — основная реляционная база данных.
- **psycopg2-binary** — драйвер для подключения к PostgreSQL.
- **python-dotenv** — загрузка переменных окружения из `.env`.
- **Pillow** — обработка изображений (аватары, превью курсов).

### 2. Кэш, очереди и автоматизация / Cache, queues & automation
- **Redis 6.1+** и **django-redis** — кэширование и сессии.
- **Celery 5.3+** + **eventlet** — асинхронные задачи (на Windows используется пул eventlet).
- **schedule** — планировщик периодических задач.
- **requests** — HTTP-запросы к внешним API.

### 3. Обработка данных / Data processing
- **pandas** и **openpyxl** — анализ данных, чтение/запись Excel (.xlsx).

### 4. Безопасность и оплата / Security & payments
- **djangorestframework-simplejwt** — JWT-аутентификация.
- **django-cors-headers** — CORS для SPA-фронтенда.
- **stripe** — платёжный шлюз для покупки курсов.

### 5. Контроль качества кода / Code quality
- **black**, **isort** — форматирование и сортировка импортов.
- **flake8** — проверка PEP 8.
- **mypy**, **django-stubs**, **django-stubs-ext** — статическая проверка типов.

### 6. Тестирование и документация API / Testing & API docs
- **pytest**, **pytest-cov**, **coverage** — тесты и покрытие.
- **drf-yasg** — Swagger-документация API.
- **IPython** — улучшенная интерактивная оболочка.

---

## ⚙️ Установка / Installation

### Клонирование репозитория / Clone the repository
```bash
git clone https://github.com/lesnicenkodaniil62-hub/Project_appendix_5
cd Project_appendix_5
```

### Создание виртуального окружения / Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux / macOS
```

### Установка зависимостей через pip / Install dependencies via pip
```bash
pip install -r requirements.txt
```

### Настройка окружения / Environment setup
1. Скопируйте `.env.template` в `.env`:
   ```bash
   copy .env.template .env    # Windows
   ```
2. Заполните переменные в `.env` (секретный ключ, параметры PostgreSQL, Redis, Email).

### Применение миграций / Apply migrations
```bash
python manage.py migrate
```

---

## 🐳 Запуск через Docker / Run via Docker

> Требуется установленный **Docker Desktop**.
> Requires **Docker Desktop** installed.

### Подготовка / Preparation
1. Убедись, что файл `.env` заполнен (пример — в `.env.template`).
2. Файл `.env` должен содержать корректные настройки PostgreSQL и Redis.

### Запуск всех сервисов / Start all services
```bash
# Сборка образов и запуск всех контейнеров (Django + PostgreSQL 18.4 + Redis + Celery)
docker-compose up --build -d

# Остановка сервисов
docker-compose down
```

---

## 🚀 Использование / Usage

```bash
# Запуск dev-сервера (локально, без Docker)
python manage.py runserver

# Создание суперпользователя
python manage.py createsuperuser

# Запуск Celery worker (Windows, пул eventlet)
celery -A config worker -l info -P eventlet
```

После запуска:
- API: `http://localhost:8000/api/`
- Swagger-документация: `http://localhost:8000/swagger/`
- Админ-панель: `http://localhost:8000/admin/`

---

## 📖 Документация / Documentation

Подробное описание проекта, настройка линтеров, список нововведений и описание тестов — в [`docs/README.md`](docs/README.md).

---

## 📄 Лицензия / License

Проект распространяется под лицензией [MIT](LICENSE).