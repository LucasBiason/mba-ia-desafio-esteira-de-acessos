# Não carregue automaticamente o .env da raiz nem imprima a configuração com chaves.
COMPOSE := docker compose --env-file /dev/null -f $(COMPOSE_YAML)

.PHONY: config build up ps logs down
config:
	$(COMPOSE) config --quiet

build:
	$(COMPOSE) build

up:
	@test -n "$${GOOGLE_API_KEY:-}$${GEMINI_API_KEY:-}" || { echo 'Exporte GOOGLE_API_KEY ou GEMINI_API_KEY no ambiente.' >&2; exit 1; }
	$(COMPOSE) up --build --wait

ps:
	$(COMPOSE) ps

logs:
	$(COMPOSE) logs --follow

down:
	$(COMPOSE) down
