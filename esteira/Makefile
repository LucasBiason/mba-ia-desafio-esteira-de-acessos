.DEFAULT_GOAL := help
COMPOSE_YAML := compose.yaml
include ../infra/compose.mk

.PHONY: help test api sistemas diretorio
help:
	@echo 'make config | build | up | ps | logs | down  — API e simuladores em contêineres'
	@echo 'make api | sistemas | diretorio             — um serviço com uv por terminal'
	@echo 'make test                                   — testes Python locais'
	@echo 'Para up, exporte GOOGLE_API_KEY ou GEMINI_API_KEY.'

test:
	cd .. && env -u TESTAR_MCP -u TESTAR_NIMBUS uv run --locked pytest -q

api:
	cd .. && uv run uvicorn esteira.api:app --host 127.0.0.1 --port 8000

sistemas:
	cd .. && uv run nimbus-sistemas

diretorio:
	cd .. && uv run nimbus-diretorio
