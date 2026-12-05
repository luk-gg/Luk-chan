# syntax=docker/dockerfile:1

FROM ghcr.io/astral-sh/uv:0.13.10-python3.12-trixie-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

COPY main.py ./
COPY src/ ./src/

# Evita executar a aplicação como root
RUN useradd \
    --system \
    --uid 10001 \
    --home-dir /app \
    appuser

USER appuser

CMD ["/app/.venv/bin/python", "main.py"]
