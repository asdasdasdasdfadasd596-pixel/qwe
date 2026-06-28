#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"

echo "==> Проверка переменных окружения..."
if [ -z "${BOT_TOKEN:-}" ]; then
  echo "ERROR: BOT_TOKEN не задан. Добавьте переменную в панели Bothost."
  exit 1
fi

echo "==> Установка зависимостей..."
pip install --no-cache-dir -r requirements.txt

echo "==> Миграции БД..."
alembic upgrade head

echo "==> Запуск бота..."
exec python run.py
