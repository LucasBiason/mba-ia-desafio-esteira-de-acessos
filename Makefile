.DEFAULT_GOAL := help
COMPOSE_YAML := infra/compose.yaml
include infra/compose.mk

.PHONY: help test test-backend test-oficial test-frontend test-e2e gates
help:
	@echo 'make config | build | up | ps | logs | down  — conjunto local via Docker Compose'
	@echo 'make -C esteira help                         — backend e simuladores sem frontend'
	@echo 'make test | test-backend | test-frontend     — testes unitários locais'
	@echo 'make gates                                   — verificações de qualidade e cobertura'
	@echo 'make test-e2e                                — só em ambiente descartável com NIMBUS_QA_ISOLADO=1'
	@echo 'Para up, exporte GOOGLE_API_KEY ou GEMINI_API_KEY.'
	@echo 'Portas locais: FRONTEND_PORT=18086 BACKEND_PORT=8000 SISTEMAS_PORT=8100 DIRETORIO_PORT=8765'

test: test-oficial test-backend test-frontend

test-oficial:
	uv run --locked pytest -q testes

test-backend:
	$(MAKE) -C esteira test

test-frontend:
	npm --prefix frontend run coverage

test-e2e:
	@test "$${NIMBUS_QA_ISOLADO:-}" = 1 || { echo 'Use somente em ambiente descartável com NIMBUS_QA_ISOLADO=1.' >&2; exit 1; }
	npm --prefix tests/e2e test

gates:
	node scripts/run-gates.mjs
