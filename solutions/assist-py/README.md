# Personal Assistant

Персональный ассистент на FastAPI. Проект используется в лабораторных работах по Docker, Docker Compose и Kubernetes.

**Автор:** Аннин Макар Дмитриевич  
**Персональный префикс:** annin  
**Номер ИСУ:** 465018  
**Порт приложения:** 8018

## Запуск через Docker Compose

Стек состоит из трёх сервисов:

- **app** — FastAPI-приложение;
- **db** — PostgreSQL 15 для постоянного хранения заметок;
- **redis** — Redis 7 для кэширования погоды.

Перед запуском скопируйте .env.example в .env и заполните персональные значения. Файл .env не коммитьте в Git.

| Сервис | Порт на хосте | Порт в контейнере |
| --- | ---: | ---: |
| Приложение | 8018 | 8018 |
| PostgreSQL | 5448 | 5432 |
| Redis | 6388 | 6379 |

~~~bash
docker compose up -d --build
docker compose ps
docker compose logs app
curl http://localhost:8018/
curl http://localhost:8018/health
curl http://localhost:8018/cache/stats
~~~

Масштабирование приложения до трёх экземпляров:

~~~bash
docker compose down
docker compose -f docker-compose.scale.yml up -d --build --scale app=3
docker compose -f docker-compose.scale.yml ps
docker compose -f docker-compose.scale.yml down
docker compose up -d
~~~

## Kubernetes

В этой лабораторной приложение, PostgreSQL и Redis запускаются в локальном кластере Minikube. Все команды ниже выполняются из каталога solutions/assist-py/.

### 1. Подготовка кластера и образа

Если кластер ещё не создан:

~~~bash
minikube start --driver=docker --cpus=2 --memory=4096
~~~

Если Minikube уже запущен, проверьте его состояние:

~~~bash
minikube status
kubectl get nodes -o wide
~~~

Соберите образ приложения и загрузите его в Minikube:

~~~bash
docker build -t annin-assistant:lab5 .
minikube image load annin-assistant:lab5
~~~

### 2. Подготовка Secret

Создайте локальный файл с реальными значениями на основе примера:

~~~bash
cp k8s/app-secret.example.yaml k8s/app-secret.yaml
~~~

В новом файле измените metadata.name на app-secret и заполните APP_SECRET, POSTGRES_PASSWORD и DATABASE_URL. Значение APP_SECRET формируется по условию задания. Файл k8s/app-secret.yaml добавлен в .gitignore и не должен попадать в GitHub.

### 3. Применение манифестов

~~~bash
kubectl apply -f k8s/
kubectl get all -o wide
kubectl get pvc
kubectl logs deploy/app
kubectl describe pod -l app=app
~~~

### 4. Доступ к приложению и проверка

Для доступа к приложению через NodePort используйте адрес узла Minikube:

~~~bash
APP_URL="http://$(minikube ip):30081"
curl "$APP_URL/"
curl "$APP_URL/health"
curl "$APP_URL/weather/Moscow"
curl "$APP_URL/weather/Moscow"
curl "$APP_URL/notes"
~~~

Для проверки заметок отправьте POST-запрос, затем получите список:

~~~bash
curl -X POST "$APP_URL/notes" \
  -H "Content-Type: application/json" \
  -d '{"text":"Kubernetes test"}'

curl "$APP_URL/notes"
~~~

Первый запрос погоды должен вернуть source: api, повторный — source: cache. В /health должны быть database: true и redis: true.

Если NodePort недоступен с хоста, запустите в отдельном терминале команду ниже и используйте выведенный адрес:

~~~bash
minikube service app --url
~~~

Чтобы остановить кластер без удаления постоянного хранилища, используйте:

~~~bash
minikube stop
~~~

Не удаляйте postgres-pvc, если хотите сохранить данные PostgreSQL.

## Эндпоинты

- GET / — приветствие, версия, имя Pod и время сервера.
- GET /me — персональные параметры владельца.
- GET /health — состояние приложения, PostgreSQL и Redis.
- GET /notes — список заметок из PostgreSQL.
- POST /notes — создание заметки (JSON-поле text).
- GET /secret/{key} — проверка секретного ключа.
- GET /weather/{city} — погода через Open-Meteo с Redis-кэшированием.
- GET /cache/stats — статистика кэша Redis.


## ЛР6: k3s на двух узлах и CI/CD

В этой работе приложение запускается в k3s-кластере из двух Ubuntu Server 24.04 машин в одной сети: annin-master и annin-worker. На master работает control plane и PostgreSQL, на worker — агент k3s. Приложение состоит из четырёх реплик и распределяется между узлами с помощью topologySpreadConstraints.

### CI в GitHub Actions

Workflow находится в корне форка: .github/workflows/ci.yml. При push в main или lab-6 выполняются два job:

1. test — установка Python 3.11-зависимостей и python -m compileall app.
2. build-and-push — multi-architecture сборка и публикация в GHCR.

Образ имеет тег sha-<short-sha> и дополнительный тег latest. В Kubernetes используется тег с SHA, а не latest.

### Развёртывание в кластере

Команды выполняются из solutions/assist-py/ на master:

~~~bash
kubectl label node annin-master role=db --overwrite
kubectl label node annin-worker role=app --overwrite
kubectl apply -f k8s/
kubectl get nodes -o wide
kubectl get pods -o wide
kubectl get services
~~~

Перед kubectl apply на master должен находиться локальный файл k8s/app-secret.yaml. Он не отслеживается Git и не должен публиковаться. PostgreSQL использует PVC postgres-pvc с local-path, поэтому Deployment закреплён за узлом annin-master.

Приложение доступно по http://<IP-master>:30018 и http://<IP-worker>:30018. Оба адреса должны возвращать ответы. Повторный запрос погоды должен использовать Redis (source: cache), а заметки должны читаться через любой узел.

### Обновление и откат

После успешного запуска workflow возьмите короткий SHA из Actions:

~~~bash
kubectl set image deployment/annin-app app=ghcr.io/vappross2/course-cont-orch-app:sha-<short-sha>
kubectl rollout status deployment/annin-app
kubectl rollout history deployment/annin-app
~~~

Откат:

~~~bash
kubectl rollout undo deployment/annin-app
kubectl rollout status deployment/annin-app
~~~

Для проверки отказоустойчивости остановите k3s-agent на worker, посмотрите kubectl get nodes и kubectl get pods -o wide на master, затем снова запустите агент.
