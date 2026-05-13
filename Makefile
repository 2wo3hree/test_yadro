SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c

# Цель по умолчанию (когда вызывают просто `make` без аргументов).
.DEFAULT_GOAL := help

# Можно переопределить из CLI: `make run IMAGE=foo:bar CONTAINER=baz`
IMAGE      ?= http-check:latest
CONTAINER  ?= http-check-run
PYTHON     ?= .venv/bin/python

.PHONY: help build run logs stop clean test

# ─── Цели ────────────────────────────────────────────────────────────────────

help: ## Показать список доступных команд
	@awk 'BEGIN {FS = ":.*?## "; printf "\nИспользование: make \033[36m<target>\033[0m\n\n"} \
	     /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@echo

build: ## Собрать Docker-образ
	docker build -t $(IMAGE) .

run: ## Запустить контейнер в фоне (предварительно удалив старый)
	@docker rm -f $(CONTAINER) >/dev/null 2>&1 || true
	docker run --name $(CONTAINER) -d -t $(IMAGE)

logs: ## Подключиться к логам контейнера (follow)
	docker logs -f $(CONTAINER)

stop: ## Остановить и удалить контейнер
	@docker rm -f $(CONTAINER) >/dev/null 2>&1 || true

clean: stop ## Удалить контейнер и образ
	@docker rmi $(IMAGE) >/dev/null 2>&1 || true

