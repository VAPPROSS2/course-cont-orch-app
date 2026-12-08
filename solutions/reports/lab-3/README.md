# Лабораторная работа №3

**Тема:** PostgreSQL, volumes, bind mounts и Docker networks  
**Студент:** Аннин Макар Дмитриевич  
**Группа:** К3320  
**ИСУ:** 465018


## Multi-stage Build

Добавлен отдельный \`Dockerfile.multistage\` с этапами \`builder\` и \`runtime\`. Сборка и проверка запуска выполняются автоматически в GitHub Actions.

- Обычный образ: 71 038 413 байт.
- Многоэтапный образ: 69 587 997 байт.
- Разница: 1 450 416 байт (примерно 2,04%).

Контейнер многоэтапной сборки успешно запустился, эндпоинт \`/health\` вернул \`healthy\`.

[Открыть успешную проверку GitHub Actions](https://github.com/VAPPROSS2/course-cont-orch-app/actions/runs/48112925607)

## Файлы отчёта

- [PDF-отчёт](ЛР3_Аннин_МД_465018.pdf)
- [Исходный файл титульной страницы](main.tex)
- [Текст отчёта](Paper.tex)
- [Многоэтапная сборка](../../assist-py/Dockerfile.multistage)
- [Стиль оформления](gost.sty)

## Скриншоты

Все пять изображений сделаны с экрана компьютера во время выполнения команд в Debian WSL2. Это реальные результаты работы Docker и приложения.

1. [Проверка API и заметок](images/step-01-api-and-notes.png)
2. [Проверка сохранения после пересоздания контейнера](images/step-02-persistence.png)
3. [Проверка bind mount](images/step-03-bind-mount.png)
4. [Проверка Docker network](images/step-04-network-isolation.png)
5. [Итоговое состояние контейнеров, тома и сети](images/step-05-final-artifact.png)

## Результат

- Приложение подключено к PostgreSQL.
- Заметки сохраняются в Docker volume annin-pgdata.
- Конфигурация подключена через bind mount.
- Приложение и PostgreSQL работают в сети annin-backend.
- Проверка /health возвращает статус healthy.

Локальный файл .env с параметрами подключения в репозиторий не добавлялся.
