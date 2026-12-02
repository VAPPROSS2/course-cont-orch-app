[Reading 92 lines from start (total: 92 lines, 0 remaining)]

# Personal Assistant

Персональный ассистент на FastAPI. Проект используется в лабораторных работах по Docker и контейнерной оркестрации.

**Автор:** Аннин Макар Дмитриевич  
**Персональный префикс:** annin  
**Номер ИСУ:** 465018  
**Порт приложения:** 8018

## Запуск через Docker Compose

Стек состоит из трёх сервисов:

- **app** — FastAPI-приложение;
- **db** — PostgreSQL 15 для постоянного хранения заметок;
- **redis** — Redis 7 для кэширования погоды.

Перед запуском скопируйте `.env.example` в `.env` и заполните персональные значения. Файл `.env` не коммитьте в Git.

Используемые порты:

| Сервис | Порт на хосте | Порт в контейнере |
| --- | ---: | ---: |
| Приложение | 8018 | 8018 |
| PostgreSQL | 5448 | 5432 |
| Redis | 6388 | 6379 |

Запуск и проверка:

```bash
docker compose up -d --build
docker compose ps
docker compose logs app
docker compose logs db
docker compose logs redis
```

Проверка API:

```bash
curl http://localhost:8018/
curl http://localhost:8018/health
curl http://localhost:8018/cache/stats
```

Остановка:

```bash
docker compose down
```

## Масштабирование приложения

Для запуска трёх экземпляров приложения используется отдельный файл `docker-compose.scale.yml`. PostgreSQL и Redis остаются общими, а Docker автоматически назначает каждому экземпляру приложения отдельный порт на хосте.

```bash
docker compose down
docker compose -f docker-compose.scale.yml up -d --build --scale app=3
docker compose -f docker-compose.scale.yml ps
```

После проверки вернитесь к основной конфигурации:

```bash
docker compose -f docker-compose.scale.yml down
docker compose up -d
```

## Переменные окружения

| Переменная | Назначение |
| --- | --- |
| APP_OWNER | Персональный префикс владельца |
| APP_SECRET | Секретный ключ приложения |
| APP_PORT | Порт FastAPI |
| POSTGRES_USER | Пользователь PostgreSQL |
| POSTGRES_PASSWORD | Пароль PostgreSQL |
| POSTGRES_DB | Имя базы данных |
| PG_PORT | Порт PostgreSQL на хосте |
| REDIS_PORT | Порт Redis на хосте |
| CACHE_TTL | Время жизни кэша в секундах |

## Эндпоинты

- `GET /` — приветствие и информация о сервисе.
- `GET /me` — персональные параметры владельца.
- `GET /health` — состояние приложения, PostgreSQL и Redis.
- `GET /notes` — список заметок из PostgreSQL.
- `POST /notes` — создание заметки.
- `GET /secret/{key}` — проверка секретного ключа.
- `GET /weather/{city}` — погода через Open-Meteo с Redis-кэшированием.
- `GET /cache/stats` — статистика кэша Redis.

[executed on device: HOME-PC (e6e0ac5b-fa1d-4b2a-ae2e-d82fd4bf130e)]