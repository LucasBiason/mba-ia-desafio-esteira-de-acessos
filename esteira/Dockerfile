FROM python:3.12-slim-bookworm AS dependencias
WORKDIR /app
RUN pip install --no-cache-dir uv==0.13.7
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

FROM python:3.12-slim-bookworm
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --system --create-home nimbus && mkdir var && chown nimbus:nimbus var
COPY --from=dependencias /app/.venv .venv
COPY dados/ dados/
COPY nimbus/ nimbus/
COPY infra/simuladores/ infra/simuladores/
COPY esteira/ esteira/
USER nimbus
ENTRYPOINT ["/app/esteira/entrypoint.sh"]
