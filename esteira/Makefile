.DEFAULT_GOAL := help
COMPOSE_YAML := compose.yaml
include ../infra/compose.mk

.PHONY: help test test-integracao api sistemas diretorio
help:
	@echo 'make config | build | up | ps | logs | down  — API e simuladores em contêineres'
	@echo 'make api | sistemas | diretorio             — um serviço com uv por terminal'
	@echo 'make test                                   — suíte local Python com cobertura de 100%'
	@echo 'make test-integracao                         — MCP e sistemas em ambiente descartável'
	@echo 'Para up, exporte GOOGLE_API_KEY ou GEMINI_API_KEY.'

test:
	cd .. && env -u TESTAR_MCP -u TESTAR_NIMBUS uv run --locked pytest -q esteira/tests --cov --cov-report=term-missing

test-integracao:
	@test "$${NIMBUS_QA_ISOLADO:-}" = 1 && test -n "$${NIMBUS_SISTEMAS_URL:-}" && test -n "$${NIMBUS_DIRETORIO_URL:-}" || { echo "Configure URLs de simuladores descartáveis e NIMBUS_QA_ISOLADO=1." >&2; exit 1; }
	cd .. && TESTAR_MCP=1 TESTAR_NIMBUS=1 uv run --locked pytest -q esteira/tests/test_api.py::test_aprovacao_em_duas_instancias esteira/tests/test_diretorio.py::test_conferencia_mcp

api:
	cd .. && uv run uvicorn esteira.api:app --host 127.0.0.1 --port 8000

sistemas:
	cd .. && uv run nimbus-sistemas

diretorio:
	cd .. && uv run nimbus-diretorio
