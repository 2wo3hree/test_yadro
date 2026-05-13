SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help

IMAGE      ?= http-check:latest
CONTAINER  ?= http-check-run
PYTHON     ?= python3
VENV       ?= .venv
INVENTORY  ?= section3/inventory.ini
PLAYBOOK   ?= section3/site.yml

.PHONY: help \
        venv run-local \
        build run logs stop clean \
        ansible-deps ansible-install ansible-check ansible-all

help: ## Показать список доступных команд
	@awk 'BEGIN {FS = ":.*?## "; printf "\nИспользование: make \033[36m<target>\033[0m\n\n"} \
	     /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@echo

# ─── Раздел 1: локальный запуск ──────────────────────────────────────────────

venv: ## Создать venv и поставить зависимости (раздел 1)
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r section1/requirements.txt

run-local: ## Запустить скрипт локально (раздел 1)
	$(VENV)/bin/python section1/http_check.py

# ─── Раздел 2: Docker ────────────────────────────────────────────────────────

build: ## Собрать Docker-образ (раздел 2)
	docker build -t $(IMAGE) -f section2/Dockerfile .

run: ## Запустить контейнер в фоне (раздел 2)
	@docker rm -f $(CONTAINER) >/dev/null 2>&1 || true
	docker run --name $(CONTAINER) -d -t $(IMAGE)

logs: ## Подключиться к логам контейнера (follow)
	docker logs -f $(CONTAINER)

stop: ## Остановить и удалить контейнер
	@docker rm -f $(CONTAINER) >/dev/null 2>&1 || true

clean: stop ## Удалить контейнер и образ
	@docker rmi $(IMAGE) >/dev/null 2>&1 || true

# ─── Раздел 3: Ansible ───────────────────────────────────────────────────────

ansible-deps: ## Установить Python-зависимости и коллекции Ansible
	$(PYTHON) -m pip install --break-system-packages -r section3/requirements.txt
	ansible-galaxy collection install community.docker community.general

ansible-install: ## Установить Docker через Ansible
	ansible-playbook -i $(INVENTORY) section3/install-docker.yml --ask-become-pass

ansible-check: ## Собрать образ и проверить скрипт через Ansible
	ansible-playbook -i $(INVENTORY) section3/run-check.yml

ansible-all: ## Полный прогон section3/site.yml
	ansible-playbook -i $(INVENTORY) $(PLAYBOOK) --ask-become-pass
