SHELL := /bin/bash

COMPOSE := docker compose
SERVICE := app

.PHONY: up down build sh pip-install test serve

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down --remove-orphans

build:
	$(COMPOSE) build --no-cache

sh:
	$(COMPOSE) run --rm $(SERVICE) bash

pip-install:
	$(COMPOSE) run --rm $(SERVICE) pip install -r requirements.txt --no-cache-dir

test:
	$(COMPOSE) run --rm $(SERVICE) pytest -q

serve:
	$(COMPOSE) run --rm -p 8080:8080 $(SERVICE) uwsgi --ini uwsgi.ini


