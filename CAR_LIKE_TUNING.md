# Запуск тюнинга car-like в Docker

## 1. Подготовка репозитория

Потребуются Git, Docker с плагином Compose (`docker compose`) и доступ в интернет
для сборки зависимостей. Склонируйте репозиторий и перейдите на ветку `develop/common`:

```bash
git clone git@github.com:haiot4105/CoRL-MPPI.git corl-mppi
cd corl-mppi
git switch develop/common
git submodule update --init --recursive
cd mppi-rl-experiments
```

В `.gitmodules` указаны SSH-адреса GitHub, поэтому для загрузки сабмодулей
должен быть настроен SSH-доступ к GitHub.

Все дальнейшие команды **на хосте** выполняются из `mppi-rl-experiments/`.

## 2. Настройка `.env`

Compose использует `mppi-rl-experiments/.env` и для подстановки параметров сборки,
и для передачи переменных в контейнер (`env_file: .env`). Файл исключён из Git. Создайте его следующей командой:

```bash
touch .env
echo USERNAME=$(whoami) >> .env
echo USER_UID=$(id -u) >> .env
echo USER_GID=$(id -g) >> .env
```

- `USERNAME` — имя пользователя **в контейнере**, например `devuser`.
- `USER_UID` и `USER_GID` — числовые UID/GID пользователя хоста. На Linux это
  позволяет записывать результаты в примонтированные папки от его имени.

## 3. Сборка образа

```bash
docker compose --env-file .env build mppi-rl-dev
```

Compose собирает образ `mppi_rl_collision_avoidance:mppi-rl-dev` с контекстом
из корня репозитория. Dockerfile устанавливает Python-зависимости, OR-Tools,
ONNX Runtime и C++/Python-пакет `mppi_rl`. Первая сборка может занять значительное
время и место на диске: нативные зависимости компилируются из исходников.

## 4. Запуск

```bash
docker compose --env-file .env up -d mppi-rl-dev
docker compose --env-file .env exec mppi-rl-dev zsh
```

Теперь команды выполняются **внутри контейнера**. Перейдите в каталог проекта:

```bash
cd ~/mppi-rl-project
```

Запуск тюнинга:

```bash
python3 -m experiments.run.pipeline.start experiments/run/pipeline/configs/car_like.yaml
```

## 5. Результаты, логи и повторный запуск

Каждый запуск создаёт каталог с именем `tuning-car-like-YYYY-MM-DD-HH-MM-SS`.
На хосте файлы находятся в `mppi-rl-experiments/`:

| Содержимое | Путь |
| --- | --- |
| Лучшие параметры в XML | `tasks/configs/tuning-car-like-<timestamp>/mppi_config.xml` и `mppi_rl_config.xml` |
| Результаты оценки | `results/tuning-car-like-<timestamp>/` |
| Подробные логи алгоритмов | `run/pipeline/logs/tuning-car-like-<timestamp>/mppi.log` и `mppi_rl.log` |
| Общий журнал Optuna | `run/tuning/car_like_mppi_optuna.log` |

Эти каталоги примонтированы с хоста: данные сохраняются после остановки
контейнера.
