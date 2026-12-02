[Reading 35 lines from start (total: 35 lines, 0 remaining)]

# Лабораторная работа №4

**Тема:** Docker Compose, PostgreSQL, Redis, кэширование и масштабирование  
**Студент:** Аннин Макар Дмитриевич  
**Группа:** К3320  
**ИСУ:** 465018

## Файлы отчёта

- [PDF-отчёт](ЛР4_Аннин_МД_465018.pdf)
- [Титульная страница](main.tex)
- [Текст отчёта](Paper.tex)
- [Стиль оформления](gost.sty)

## Реальные скриншоты

Скриншоты сделаны с экрана компьютера во время запуска Docker Compose и проверки сервисов в Debian WSL2.

1. [Запуск Compose и проверка API](images/step-01-compose-stack.png)
2. [Логи запуска PostgreSQL, Redis и приложения](images/step-02-startup-logs.png)
3. [Проверка кэширования погоды в Redis](images/step-03-redis-cache.png)
4. [Проверка Docker-сети](images/step-04-network-inspect.png)
5. [Масштабирование до трёх экземпляров](images/step-05-scale-three-apps.png)
6. [Проверка здоровья экземпляров и общего кэша](images/step-06-health-and-shared-cache.png)
7. [Итоговое состояние основного Compose-стека](images/step-07-final-artifact.png)

## Результат

- PostgreSQL, Redis и FastAPI запускаются через Docker Compose.
- Проверки здоровья сервисов настроены.
- Redis кэширует ответ погоды на 120 секунд.
- Три экземпляра приложения используют общие PostgreSQL и Redis.
- После проверки масштабирования восстановлен основной стек из трёх сервисов.

Файл .env с реальными значениями хранится только локально. В репозитории находится .env.example без паролей.

[executed on device: HOME-PC (e6e0ac5b-fa1d-4b2a-ae2e-d82fd4bf130e)]