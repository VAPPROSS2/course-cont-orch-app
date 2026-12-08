# Лабораторная работа №5

**Тема:** Введение в Kubernetes: развёртывание приложения с PostgreSQL и Redis  
**Студент:** Аннин Макар Дмитриевич  
**Группа:** К3320  
**ИСУ:** 465018

## Файлы отчёта

- [PDF-отчёт](ЛР5_Аннин_МД_465018.pdf)
- [Титульная страница](main.tex)
- [Текст отчёта](Paper.tex)
- [Подробное сравнение с ЛР4 и подготовка к защите](Подготовка_к_защите_ЛР5.md)
- [Стиль оформления](gost.sty)

## Реальные скриншоты

Скриншоты сделаны с экрана компьютера во время работы Minikube и проверки приложения.

1. [Кластер, поды, сервисы и PVC](images/step-01-cluster-resources.png)
2. [ConfigMap и Secret без раскрытия значений](images/step-02-configmap-secret.png)
3. [Hostname пода и проверка API](images/step-03-api-health.png)
4. [Кэширование погоды в Redis](images/step-04-redis-cache.png)
5. [Сохранение заметок после перезапуска PostgreSQL](images/step-05-postgres-persistence.png)
6. [ReadinessProbe, LivenessProbe и Ready=True](images/step-06-probes.png)


## Чем ЛР5 отличается от ЛР4

В ЛР4 приложение, PostgreSQL и Redis запускались через Docker Compose. В ЛР5 те же компоненты перенесены в Kubernetes:

- Compose-сервисы заменены Pod и Deployment.
- Внутренние адреса PostgreSQL и Redis выдаются через ClusterIP Service.
- Для внешнего доступа к приложению используется NodePort 30081.
- Настройки вынесены в ConfigMap, секреты — в Secret.
- Docker volume для базы заменён на PersistentVolumeClaim.
- Вместо одного Docker HEALTHCHECK дополнительно настроены ReadinessProbe и LivenessProbe.

В ЛР5 используется локальный одноузловой кластер Minikube. Вторая физическая машина для этой работы не нужна. Подробное сравнение и объяснение проб добавлены в `Paper.tex`.


## Автоматическая проверка Kubernetes

Одноузловой Minikube-кластер успешно прошёл дополнительную интеграционную проверку в GitHub Actions:

- приложение, PostgreSQL и Redis перешли в Ready;
- PVC PostgreSQL получил статус Bound и размер 1 GiB;
- \`/health\` вернул healthy, подключения к PostgreSQL и Redis доступны;
- заметка сохранилась после удаления и пересоздания Pod PostgreSQL;
- в Pod приложения присутствуют ReadinessProbe и LivenessProbe.

[Открыть успешный запуск Minikube-проверки](https://github.com/VAPPROSS2/course-cont-orch-app/actions/runs/48113499891)

## Результат

- Приложение, PostgreSQL и Redis работают в Kubernetes.
- PostgreSQL использует PVC размером 1 GiB.
- Конфигурация приложения хранится в ConfigMap, секретные данные — в Secret.
- Приложение доступно через NodePort 30081.
- /health возвращает healthy, PostgreSQL и Redis доступны.
- Первый запрос погоды идёт из API, повторный — из Redis.
- Заметки сохраняются после пересоздания пода PostgreSQL.
- Readiness- и liveness-пробы проходят успешно.

Настоящий файл app-secret.yaml с паролями и ключом не добавлен в GitHub. В отчёте приведён только учебный пример app-secret.example.yaml.

Репозиторий: https://github.com/VAPPROSS2/course-cont-orch-app/tree/lab-5
