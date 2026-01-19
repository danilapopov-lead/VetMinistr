# Базовый образ с Python
FROM python:3.12-slim AS builder

# Устанавливаем uv
RUN pip install --no-cache-dir uv

WORKDIR /app

# Сначала копируем только файлы зависимостей
COPY pyproject.toml uv.lock ./

# Устанавливаем зависимости в отдельный слой
RUN uv sync --frozen --no-dev

# Теперь копируем весь проект
COPY . .

# Команда запуска
CMD ["uv", "run", "python", "main.py"]
