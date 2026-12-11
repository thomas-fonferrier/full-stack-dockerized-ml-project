FROM python:3.15-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /uvx /bin/

WORKDIR /app
COPY pyproject.toml uv.lock README.md /app/
RUN uv sync --locked --no-install-project

COPY src/ /app/src/
COPY model.pkl /app/model.pkl
RUN uv sync --locked

CMD ["uv", "run", "uvicorn", "server.app:app", "--host", "0.0.0.0", "--port", "8000"]
