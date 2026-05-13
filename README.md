# test_yadro

HTTP status checker для сервиса
[httpstat.us](https://tools-httpstatus.pickup-services.com/).

Скрипт выполняет 5 запросов — по одному на каждый класс ответов
(1xx, 2xx, 3xx, 4xx, 5xx) — через эндпоинт `random/{range}`.

## Пример вывода
![alt text](image.png)

## Структура репозитория

- `section1/` — Python-скрипт и зависимости (раздел 1).
- `section2/` — Dockerfile для сборки и запуска в контейнере (раздел 2).
- `section3/` — Ansible-плейбуки для установки Docker и проверки скрипта (раздел 3).
- `Makefile` — единая точка входа для всех трёх разделов.

## Использование Makefile

`make` без аргументов покажет список доступных целей. Все команды запускаются из корня репозитория.

### Раздел 1. Локальный запуск

```sh
make venv        # создать .venv и поставить зависимости
make run-local   # запустить скрипт через .venv
```

### Раздел 2. Docker

```sh
make build       # собрать образ (контекст = корень репо, -f section2/Dockerfile)
make run         # запустить контейнер в фоне
make logs        # follow-логи контейнера
make stop        # остановить и удалить контейнер
make clean       # удалить контейнер и образ
```

Переменные можно переопределить из CLI: `make run IMAGE=foo:bar CONTAINER=baz`.

### Раздел 3. Ansible

Зависимости перечислены в `section3/requirements.txt` (`ansible`, `requests`, `docker` — Docker SDK нужен модулям из `community.docker`). Их и две коллекции Ansible ставит `make ansible-deps`:

```sh
make ansible-deps      # один раз: pip install + ansible-galaxy collection install
make ansible-install   # установить Docker на целевой хост (sudo-пароль будет запрошен)
make ansible-check     # собрать образ и проверить скрипт через docker logs
make ansible-all       # полный прогон site.yml (install + check)
```

Если ставишь Ansible вручную (без `make ansible-deps`), нужно поставить и Python-библиотеки в тот же интерпретатор, который Ansible использует на хосте:

```sh
python3 -m pip install --break-system-packages -r section3/requirements.txt
ansible-galaxy collection install community.docker community.general
```

По умолчанию используется `section3/inventory.ini` с `localhost`

`run-check.yml` синхронно запускает контейнер, проверяет код возврата (`assert ExitCode == 0`) и выводит `docker logs` через Ansible (`debug`).
