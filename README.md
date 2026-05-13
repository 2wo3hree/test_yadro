# test_yadro

HTTP status checker для сервиса
[httpstat.us](https://tools-httpstatus.pickup-services.com/).

Скрипт выполняет 5 запросов — по одному на каждый класс ответов
(1xx, 2xx, 3xx, 4xx, 5xx) — через эндпоинт `random/{range}`

## Запуск локально

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python http_check.py
```

## Запуск через Docker (Make)

```sh
make build   # собрать образ
make run     # запустить контейнер в фоне
make logs    # смотреть логи
make stop    # остановить и удалить контейнер
make clean   # удалить контейнер и образ
```

`make` без аргументов показывает список доступных целей.

Переменные `IMAGE` и `CONTAINER` можно переопределить из CLI:

```sh
make run IMAGE=foo:bar CONTAINER=baz
```
