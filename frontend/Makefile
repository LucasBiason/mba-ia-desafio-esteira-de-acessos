.DEFAULT_GOAL := help
COMPOSE ?= docker compose

.PHONY: help setup config build up down ps logs gates test dev lint

help:
	@printf '%s\n' \
	  'make setup   Instala as dependências pelo lockfile' \
	  'make dev     Inicia Vite em 127.0.0.1' \
	  'make config  Valida o Compose' \
	  'make build   Constrói a imagem da interface e dos testes' \
	  'make up      Inicia o painel local no Linux (porta 18086)' \
	  'make ps      Lista os containers deste projeto' \
	  'make logs    Acompanha os logs da interface' \
	  'make gates   Roda lint, testes e build no Docker' \
	  'make test    Executa os mesmos testes de make gates' \
	  'make down    Para os containers do frontend'
setup:
	npm ci
dev:
	npm run dev
lint:
	npm run lint
config:
	$(COMPOSE) --profile checks config --quiet
build:
	$(COMPOSE) --profile checks build
up:
	$(COMPOSE) up --detach --build --wait
down:
	$(COMPOSE) --profile checks down
ps:
	$(COMPOSE) --profile checks ps --all
logs:
	$(COMPOSE) logs --follow frontend
gates:
	$(COMPOSE) run --rm --build frontend-gates
test: gates
