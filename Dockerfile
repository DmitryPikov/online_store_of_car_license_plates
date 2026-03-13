# Указываем базовый образ
FROM python:3.14-alpine

# Устанавливаем рабочую директорию в контейнере
WORKDIR /app

# Устанавливаем системные зависимости для компиляции
RUN apk add --no-cache \
    gcc \
    musl-dev \
    python3-dev \
    attr-dev \
    linux-headers

# Устанавливаем Poetry
RUN pip install poetry

# Копируем файлы с зависимостями Poetry
COPY pyproject.toml poetry.lock* README.md ./

# Настраиваем Poetry: не создавать виртуальное окружение (используем системный Python)
RUN poetry config virtualenvs.create false

# Устанавливаем зависимости проекта
RUN poetry install --no-interaction --no-ansi --no-root

# Копируем остальные файлы проекта в контейнер
COPY . .

# Открываем порт 8000 для взаимодействия с приложением
EXPOSE 8000

# Определяем команду для запуска приложения
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]