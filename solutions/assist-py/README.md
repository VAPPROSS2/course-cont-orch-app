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


### Чем Kubernetes в ЛР5 отличается от Docker Compose в ЛР4

В ЛР4 стек запускался как Compose-проект на одном Docker-хосте. Масштабирование приложения выполнялось параметром \`--scale app=3\`. В ЛР5 Kubernetes управляет ресурсами кластера:

| В ЛР4 (Compose) | В ЛР5 (Kubernetes) |
| --- | --- |
| Compose-сервис и контейнер | Pod, которым управляет Deployment |
| \`docker compose up -d\` | \`kubectl apply -f k8s/\` |
| Имена сервисов в сети Compose | DNS-имена Service типа ClusterIP |
| Публикация портов через \`ports\` | NodePort для внешнего доступа к приложению |
| Файл \`.env\` | ConfigMap и Secret |
| Именованный Docker volume | PersistentVolumeClaim |
| Docker HEALTHCHECK | ReadinessProbe и LivenessProbe |

Kubernetes не просто запускает контейнеры. Deployment хранит желаемое состояние и восстанавливает Pod, если тот пропал. ReadinessProbe временно убирает неготовый Pod из обслуживания запросов, а LivenessProbe помогает обнаружить зависшее приложение и перезапустить его.

Для ЛР5 достаточно одного локального узла Minikube. Вторая физическая машина не требуется.

## Эндпоинты

- GET / — приветствие, версия, имя Pod и время сервера.
- GET /me — персональные параметры владельца.
- GET /health — состояние приложения, PostgreSQL и Redis.
- GET /notes — список заметок из PostgreSQL.
- POST /notes — создание заметки (JSON-поле text).
- GET /secret/{key} — проверка секретного ключа.
- GET /weather/{city} — погода через Open-Meteo с Redis-кэшированием.
- GET /cache/stats — статистика кэша Redis.
