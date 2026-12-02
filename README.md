# Контейнеризация и оркестрация приложений

[![CI](https://github.com/VAPPROSS2/course-cont-orch-app/actions/workflows/ci.yml/badge.svg?branch=lab-6)](https://github.com/VAPPROSS2/course-cont-orch-app/actions/workflows/ci.yml?query=branch%3Alab-6)

Осень 2026. Преподаватель: Аминов Натиг Сабит оглы. На курсе последовательно развиваем одно приложение: от контейнера Docker до Kubernetes и CI/CD.

## Быстрые действия

| Мне нужно | Куда перейти |
|---|---|
| Начать курс и подготовить окружение | [Быстрый старт](syllabus/start.md) |
| Найти задание | [Лабораторные работы](labs/README.md) |
| Подготовить отчёт и записаться на защиту | [Сдача и защита](syllabus/submission.md) |
| Понять баллы и условия закрытия курса | [Оценивание](assessment/README.md) |
| Узнать про экзамен | [Экзамен](assessment/exam.md) |
| Найти материалы или решить проблему | [Материалы](materials/README.md), [частые вопросы](materials/faq.md) |

## Маршрут курса

| Работа | Тема | Перед началом | Минимум / максимум |
|---|---|---|---|
| [ЛР №1](labs/01-docker.md) | Команды Docker и диагностика | Подготовьте Docker, терминал и форк | 2,5 / 5 |
| [ЛР №2](labs/02-docker-image.md) | Dockerfile, образы и healthcheck | Продолжайте в своём форке после ЛР №1 | 5 / 10 |
| [ЛР №3](labs/03-persistence.md) | Данные и сети | Продолжайте проект ЛР №2 | 5 / 10 |
| [ЛР №4](labs/04-compose.md) | Docker Compose | Продолжайте проект ЛР №3 | 7,5 / 15 |
| [ЛР №5](labs/05-kubernetes.md) | Kubernetes | Стек из ЛР №4 | 7,5 / 15 |
| [ЛР №6](labs/06-k8s-cicd.md) | Два узла и CI/CD | Результат ЛР №5, напарник | 7,5 / 15 |

Все работы, включая ЛР №1, хранятся в своём форке с веткой `lab-N`. Отчёт оформляется в LaTeX: PDF и исходники размещаются в `solutions/reports/lab-N/`; начиная с ЛР №2 приложение ведётся в `solutions/assist-py/`.

Используйте [комплект LaTeX и инструкцию Overleaf](materials/report-format.md). На платформе размещаются ссылки на ветку и PDF; общий диск и PR с решением преподавателю не используются.

## Дедлайны и защита

Дедлайны и запись находятся на [платформе курса](https://sdaesh.fpin-projects.ru/subjects/889ec78f-2e1f-44b3-ab2d-bb7779e52f13). Дату опоздания определяет защита, а не загрузка отчёта: после дедлайна применяется разовый штраф −2 балла за работу.

Подробные правила, контакты и ресурсы собраны в [программе курса](syllabus/course.md). Инструкции по сдаче и расчёту баллов находятся на отдельных страницах по ссылкам выше.


## CI/CD и кластер (ЛР6)

CI запускается при каждом push в main или lab-6, а также вручную через GitHub Actions. Сначала job test устанавливает зависимости и проверяет синтаксис Python. После успешной проверки job build-and-push собирает multi-architecture Docker-образ (linux/amd64 и linux/arm64) и публикует его в GitHub Container Registry (GHCR).

### Схема

~~~text
Git push (lab-6)
       |
       v
GitHub Actions: test -> build-and-push
       |
       v
GHCR: ghcr.io/vappross2/course-cont-orch-app:sha-<short-sha>
       |
       v
k3s cluster (одна локальная сеть)
  annin-master (role=db) <--- Flannel VXLAN ---> annin-worker (role=app)
       |                                         |
       +---- annin-app: 4 replicas ---------------+
       |        равномерное распределение по двум узлам
       |
       +---- PostgreSQL + local-path PVC (только master)
       +---- Redis (внутренний ClusterIP)
       |
       +---- Service annin-app: NodePort 30018
~~~

Узлы называются annin-master и annin-worker. PostgreSQL закреплён за master, потому что local-path хранит данные на диске конкретного узла. Приложение не закрепляется за одним узлом: topologySpreadConstraints распределяет четыре реплики между master и worker.

### Развёртывание

Команды выполняются из solutions/assist-py/ на master после того, как оба узла имеют статус Ready:

~~~bash
kubectl label node annin-master role=db --overwrite
kubectl label node annin-worker role=app --overwrite
kubectl apply -f k8s/
kubectl get nodes -o wide
kubectl get pods -o wide
kubectl get services
~~~

Локальный k8s/app-secret.yaml с паролями и APP_SECRET не хранится в Git. Перед применением манифестов он должен быть создан на master; токен k3s также остаётся только локально.

Приложение доступно через http://<IP-любого-узла>:30018. Для проверки используйте /, /health, /weather/Moscow и /notes.

### Обновление и откат

После успешной сборки в Actions возьмите короткий SHA и используйте соответствующий тег sha-<short-sha>:

~~~bash
kubectl set image deployment/annin-app app=ghcr.io/vappross2/course-cont-orch-app:sha-<short-sha>
kubectl rollout status deployment/annin-app
kubectl rollout history deployment/annin-app
~~~

Откат к предыдущей ревизии:

~~~bash
kubectl rollout undo deployment/annin-app
kubectl rollout status deployment/annin-app
~~~

Для проверки отказоустойчивости на worker временно остановите агент (sudo systemctl stop k3s-agent), проверьте состояние узлов и подов на master, затем верните его (sudo systemctl start k3s-agent).
