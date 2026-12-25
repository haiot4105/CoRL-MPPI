# Запуск тюнинга car-like и diff-drive в Docker

Инструкция запускает тюнинг двух моделей кинематики одновременно в одном
контейнере: car-like (`car_like.yaml`) и diff-drive (`diff_drive.yaml`).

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

Для клонирования репозитория и загрузки сабмодулей должен быть настроен
SSH-доступ к GitHub.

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

На хосте запустите контейнер и войдите в него из первого терминала:

```bash
docker compose --env-file .env up -d mppi-rl-dev
docker compose --env-file .env exec mppi-rl-dev zsh
```

Теперь команды выполняются **внутри контейнера**. Перейдите в каталог проекта:

```bash
cd ~/mppi-rl-project
```

В первом терминале запустите тюнинг car-like:

```bash
python3 -m experiments.run.pipeline.start experiments/run/pipeline/configs/car_like.yaml
```

Во втором терминале на хосте перейдите в `corl-mppi/mppi-rl-experiments`
и войдите в тот же контейнер:

```bash
docker compose --env-file .env exec mppi-rl-dev zsh
```

Внутри контейнера запустите тюнинг diff-drive:

```bash
cd ~/mppi-rl-project
python3 -m experiments.run.pipeline.start experiments/run/pipeline/configs/diff_drive.yaml
```

Оба pipeline работают одновременно. Для car-like настраиваются `mppi` и
`mppi_rl`, для diff-drive — `mppi`, `mppi_rl` и `mppi_n_step`. После тюнинга
каждого алгоритма pipeline сохраняет лучшие параметры в XML и запускает оценку
на соответствующих сценариях.

В обоих pipeline задано `execution.max_parallel_algorithms: 1`: одновременно
тюнится по одному алгоритму каждой модели. Число trials и их параллелизм
задаются через `study.n_trials` и `study.n_jobs` в соответствующих файлах
`run/tuning/tuning_configs/`. 

## 5. Результаты, логи и повторный запуск

Каждый pipeline создаёт отдельные каталоги с именами
`tuning-car-like-YYYY-MM-DD-HH-MM-SS` и `tuning-diff-drive-YYYY-MM-DD-HH-MM-SS`.
На хосте файлы находятся в `mppi-rl-experiments/`:

| Содержимое | Car-like | Diff-drive |
| --- | --- | --- |
| Лучшие параметры в XML | `tasks/configs/tuning-car-like-<timestamp>/` | `tasks/configs/tuning-diff-drive-<timestamp>/` |
| Результаты оценки | `results/tuning-car-like-<timestamp>/` | `results/tuning-diff-drive-<timestamp>/` |
| Подробные логи алгоритмов | `run/pipeline/logs/tuning-car-like-<timestamp>/` | `run/pipeline/logs/tuning-diff-drive-<timestamp>/` |

XML и логи названы по алгоритмам: `mppi_config.xml`, `mppi_rl_config.xml`,
`mppi.log`, `mppi_rl.log`; для diff-drive также `mppi_n_step_config.xml`
и `mppi_n_step.log`. Общий журнал Optuna для обеих моделей —
`run/tuning/mppi_optuna.log`.

Эти каталоги примонтированы с хоста: данные сохраняются после остановки
контейнера.
