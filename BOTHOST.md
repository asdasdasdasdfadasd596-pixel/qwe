# Деплой на Bothost

## Структура репозитория

```
/
├── Dockerfile
├── requirements.txt
├── start.sh
├── run.py
├── alembic.ini
├── app/
└── alembic/
```

Все файлы должны быть **в корне репозитория**, без вложенных папок.

## Настройки панели Bothost

| Параметр | Значение |
|----------|----------|
| Git URL | ссылка на ваш репозиторий |
| Ветка | `main` |
| Собственный Dockerfile | **ВКЛ** |
| Главный файл | пусто (или `run.py`) |
| Команда запуска | пусто (запуск через Dockerfile) |
| Домен | **ВЫКЛ** (бот на polling) |

## Переменные окружения

Обязательные:

```
BOT_TOKEN=123456:ABC...
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db?sslmode=require
REDIS_URL=rediss://default:password@host:6379
ADMIN_USERNAMES=guqca,Pyupla
LOCAL_MODE=false
```

- `BOT_TOKEN` — токен от @BotFather
- `DATABASE_URL` — Neon/Supabase; для SSL добавьте `?sslmode=require`
- `REDIS_URL` — полный URL Upstash с `rediss://` и паролем
- **Не включайте** `LOCAL_MODE=true` на хостинге

## Что делает start.sh

1. Проверяет наличие `BOT_TOKEN`
2. `pip install -r requirements.txt` (нужно, если Bothost монтирует `/app` поверх образа)
3. `alembic upgrade head`
4. `python run.py`

## Деплой без своего Dockerfile

Если сборка образа не проходит:

| Параметр | Значение |
|----------|----------|
| Собственный Dockerfile | **ВЫКЛ** |
| Команда запуска | `bash start.sh` |

## Проверка в терминале Bothost

```bash
pip install -r requirements.txt
python -c "import sqlalchemy; print('OK', sqlalchemy.__version__)"
bash start.sh
```

## Частые ошибки

| Ошибка | Решение |
|--------|---------|
| `bad interpreter` / `^M` | Используйте `bash start.sh`; в Dockerfile уже есть `sed` для CRLF |
| `ValidationError` / `bot_token` | Задайте `BOT_TOKEN` в переменных окружения Bothost |
| `could not connect to server` | Добавьте `?sslmode=require` в `DATABASE_URL` |
| `Authentication required` (Redis) | Укажите полный `REDIS_URL` от Upstash |
| `No module named 'app'` | Запускайте через `python run.py` или `bash start.sh` |
| Контейнер `restarting` | Смотрите runtime-логи; обычно БД, Redis или `BOT_TOKEN` |
