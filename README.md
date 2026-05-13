# test_yadro

HTTP status checker для сервиса
[httpstat.us](https://tools-httpstatus.pickup-services.com/).

Скрипт выполняет 5 запросов — по одному на каждый класс ответов
(1xx, 2xx, 3xx, 4xx, 5xx) — через эндпоинт `random/{range}`
## Запуск

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python http_check.py
```
