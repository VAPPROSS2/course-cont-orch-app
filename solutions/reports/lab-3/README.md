[Reading 33 lines from start (total: 33 lines, 0 remaining)]

# Лабораторная работа №3

**Тема:** PostgreSQL, volumes, bind mounts и Docker networks  
**Студент:** Аннин Макар Дмитриевич  
**Группа:** К3320  
**ИСУ:** 465018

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

[executed on device: HOME-PC (e6e0ac5b-fa1d-4b2a-ae2e-d82fd4bf130e)]