# Personal Assistant

Персональный ассистент на FastAPI. Проект используется в лабораторных работах по Docker и контейнерной оркестрации.

**Автор:** Аннин Макар Дмитриевич  
**Персональный префикс:** `annin`  
**Персональный порт:** `5448`

## Сборка и запуск

Перед запуском задайте персональный секрет в переменной окружения текущего терминала (не записывайте его в репозиторий):

```bash
export APP_SECRET='ваш_персональный_секрет'
```

Затем выполните:

```bash
docker build -t annin-assistant:v1 .
docker run -d \
  --name annin-assistant-1 \
  -p 5448:5448 \
  -e APP_OWNER=annin \
  -e APP_SECRET="$APP_SECRET" \
  annin-assistant:v1
```

Не сохраняйте секрет в репозитории и не добавляйте файл `.env` в Git.


## Многоэтапная сборка Docker-образа

Файл \`Dockerfile.multistage\` содержит два этапа:

1. \`builder\` — создаёт виртуальное окружение и устанавливает зависимости.
2. \`runtime\` — получает готовое окружение через \`COPY --from=builder\` и копирует исходный код приложения.

В финальный образ не переносятся временные файлы и инструменты, которые использовались только при подготовке зависимостей.

Сборка и проверка:

\`\`\`bash
docker build -f Dockerfile.multistage -t annin-assistant:v3-multistage .
docker image ls annin-assistant
docker image inspect annin-assistant:v3-multistage --format='{{.Size}}'
docker run -d --name annin-assistant-multistage -p 8018:5448 annin-assistant:v3-multistage
curl http://localhost:8018/health
docker rm -f annin-assistant-multistage
\`\`\`

Для сравнения соберите обычный образ командой \`docker build -t annin-assistant:v3 .\` и сравните размеры через \`docker image ls annin-assistant\`. Размеры нужно записывать по фактическому выводу Docker, а не оценивать заранее.

## Переменные окружения

| Переменная | Назначение | Значение |
| --- | --- | --- |
| `APP_OWNER` | Имя владельца, отображается в ответах API | `annin` |
| `APP_SECRET` | Секрет для эндпоинта `/secret/{key}` | задаётся при запуске |
| `PORT` | Порт Uvicorn внутри контейнера | `5448` |

## Проверка

```bash
curl http://localhost:5448/
curl http://localhost:5448/me
curl -X POST http://localhost:5448/notes \
  -H "Content-Type: application/json" \
  -d '{"text":"ЛР2: сборка образа"}'
curl http://localhost:5448/notes
curl "http://localhost:5448/secret/$APP_SECRET"
```

Проверка готовности приложения:

```bash
curl http://localhost:5448/health
```

## Эндпоинты

- `GET /` — приветствие и информация о сервисе.
- `GET /me` — персональные параметры владельца.
- `GET /health` — состояние приложения.
- `GET /notes` — список заметок.
- `POST /notes` — создание заметки.
- `GET /secret/{key}` — проверка секретного ключа.
- `GET /weather/{city}` — погода через Open-Meteo.
