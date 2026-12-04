# Документация LMS-платформы / LMS Platform Documentation

> Полное описание проекта, настройки окружения, линтеров, список реализованных функций и отчёт по тестированию.
> Full project description, environment setup, linters configuration, list of implemented features and testing report.

🔙 [Назад к корневому README / Back to root README](../README.md)

---

## 📖 1. Полное описание проекта / Full project description

**LMS-платформа** — это веб-приложение на базе Django и Django REST Framework, построенное по архитектуре SPA-бэкенда. Основная идея проекта вдохновлена принципами из книги «Атомные привычки» и адаптирована под формат образовательной платформы:

- Любой зарегистрированный пользователь может **создавать и публиковать** свои курсы и полезные материалы.
- Другие пользователи могут **проходить курсы**, отслеживать прогресс и получать обратную связь.
- Реализована **монетизация** через платёжный шлюз Stripe — авторы курсов могут продавать свои материалы.
- Поддерживаются **асинхронные задачи** (Celery + Redis): отправка писем, обработка видео, периодические отчёты.
- Используется **PostgreSQL 18.4** как основная БД и **Redis** как брокер задач и кэш.

---

## ⚙️ 2. Настройка / Setup

### 2.1. Переменные окружения / Environment variables

Все секреты и настройки вынесены в файл `.env` (не коммитится в Git). Пример — в `.env.template`.

| Переменная | Описание |
|---|---|
| `SECRET_KEY` | Секретный ключ Django |
| `DEBUG` | Режим отладки (`True` / `False`) |
| `NAME`, `USER`, `PASSWORD`, `HOST`, `PORT` | Параметры подключения к PostgreSQL 18.4 |
| `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` | URL Redis для Celery |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL` | Учётные данные SMTP (Mail.ru) |

### 2.2. Настройка линтеров / Linters setup

#### `.flake8`
```ini
[flake8]
max-line-length = 119
ignore = E402, E251, E203
exclude = .git, .venv, __pycache__, venv
```

#### `pyproject.toml`

**Black** — форматирование кода:
```toml
[tool.black]
line-length = 119
target-version = ['py312']
```

**isort** — сортировка импортов:
```toml
[tool.isort]
profile = "black"
line_length = 119
known_third_party = ["django", "rest_framework"]
```

**mypy** — проверка типов:
```toml
[tool.mypy]
plugins = ["mypy_django_plugin.main"]
python_version = "3.12"
ignore_missing_imports = true
disallow_untyped_defs = true
warn_return_any = true
warn_unused_configs = true
check_untyped_defs = true

# Исключения из строгой типизации (тестовые файлы)
[[tool.mypy.overrides]]
module = [
    "*.tests",
    "*.tests.*",
    "*.management.commands.test_api",
]
disallow_untyped_defs = false
ignore_errors = false

[tool.django-stubs]
django_settings_module = "config.settings"
```

> ⚠️ Все комментарии в коде оформляются на двух языках (русский + английский) блоками с разделителем `# ============================================`.

---

## 🆕 3. Нововведения и функции / Features & changelog

### Нововведения для пользователей / User-facing features
- Регистрация и аутентификация через JWT (SimpleJWT).
- Публикация курсов и учебных материалов.
- Прохождение курсов с отслеживанием прогресса.
- Покупка курсов через Stripe.
- Подписка на уведомления по email.

### Технические нововведения / Technical features
- Полная типизация кода (mypy + django-stubs, `disallow_untyped_defs = true`).
- Покрытие тестами не менее 80%.
- Swagger-документация API через `drf-yasg`.
- Контейнеризация через Docker (Django + PostgreSQL 18.4 + Redis + Celery).
- Git-схема: `main` → `developer` → `feature/*`.

> Дальнейшие функции будут описаны в последующих обновлениях.
> Further features will be described in subsequent updates.

---

## 🧪 4. Тестирование / Testing

### Инструменты / Tools
- **pytest** — основной фреймворк для тестов.
- **pytest-cov** и **coverage** — измерение покрытия кода.
- **unittest.mock** (`Mock`, `patch`) — мокирование внешних зависимостей.

### Что проверяется / What is tested
- Модели и валидация данных.
- ViewSets и API-эндпоинты (включая права доступа).
- Сериализаторы и бизнес-логика.
- Celery-задачи (с мокированием брокера).
- Интеграция с платёжным шлюзом Stripe (mock-режим).

### Запуск тестов / Run tests
```bash
# Все тесты с отчётом о покрытии
pytest --cov=. --cov-report=term-missing

# Только конкретное приложение
pytest apps/courses/
```

> 📊 Целевое покрытие — **не менее 80%**, чем больше — тем лучше.

---

## 📂 5. Структура проекта / Project structure

```
Project_appendix_5/
├── config/              # Настройки Django (settings, urls, celery)
├── apps/                # Приложения (users, courses, payments и т.д.)
├── docs/                # Документация (этот файл)
├── manage.py
├── requirements.txt
├── pyproject.toml
├── .env.template
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

🔙 [Назад к корневому README / Back to root README](../README.md)

