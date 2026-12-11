FROM python:3.15-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /uvx /bin/

WORKDIR /app
COPY pyproject.toml uv.lock README.md /app/
RUN uv sync --locked --no-install-project

COPY src/ /app/src/
COPY data/ /app/data/
RUN uv sync --locked

ENV PORT=8501
CMD ["sh", "-c", "uv run streamlit run src/client/app.py --server.address 0.0.0.0 --server.port ${PORT}"]
