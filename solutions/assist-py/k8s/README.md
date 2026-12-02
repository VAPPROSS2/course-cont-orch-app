# Kubernetes manifests

Файлы в этом каталоге разворачивают Personal Assistant в Minikube. Все команды выполняются из каталога solutions/assist-py/.

## Состав

- postgres-pvc.yaml — постоянный том для PostgreSQL.
- postgres-deployment.yaml и postgres-service.yaml — база данных и внутренний сервис.
- redis-deployment.yaml и redis-service.yaml — Redis и внутренний сервис.
- app-configmap.yaml — несекретные параметры приложения.
- app-secret.example.yaml — пример секрета с заменителями.
- app-secret.yaml — локальный файл с настоящими значениями; он исключён из Git.
- app-deployment.yaml и app-service.yaml — приложение и NodePort-сервис.

## Подготовка секрета

Скопируйте пример:

~~~bash
cp k8s/app-secret.example.yaml k8s/app-secret.yaml
~~~

В локальном файле измените metadata.name на app-secret и заполните APP_SECRET, POSTGRES_PASSWORD и DATABASE_URL. Не отправляйте app-secret.yaml в репозиторий.

## Развёртывание

~~~bash
docker build -t annin-assistant:lab5 .
minikube image load annin-assistant:lab5
kubectl apply -f k8s/
kubectl get all -o wide
kubectl get pvc
~~~

Для доступа к приложению через NodePort:

~~~bash
APP_URL="http://$(minikube ip):30081"
curl "$APP_URL/health"
~~~

Если NodePort недоступен с хоста, используйте:

~~~bash
minikube service app --url
~~~

## Остановка

~~~bash
minikube stop
~~~

Остановка Minikube не удаляет PVC. Не удаляйте postgres-pvc, если хотите сохранить данные базы.


## ЛР6: двухузловой k3s-кластер

Манифесты применяются на master из каталога solutions/assist-py/. Перед применением должны существовать Secret app-secret и узлы с метками role=db и role=app.

- annin-app — четыре реплики приложения; selector app: annin-app.
- topologySpreadConstraints распределяет реплики по hostname двух узлов.
- annin-app Service — NodePort 30018, порт приложения 8018.
- postgres закреплён на master через nodeSelector: role: db.
- postgres-pvc использует local-path, поэтому база хранится на диске master.
- redis остаётся внутренним сервисом кластера.

~~~bash
kubectl label node annin-master role=db --overwrite
kubectl label node annin-worker role=app --overwrite
kubectl apply -f k8s/
kubectl get pods -o wide
kubectl get svc
~~~

Образ приложения должен ссылаться на опубликованный в GHCR тег sha-<short-sha>. Не используйте latest в Deployment. Реальный app-secret.yaml не добавляйте в Git.
