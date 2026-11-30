FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-group deploy
COPY frontend/ ./
EXPOSE 8080
CMD ["uv", "run", "--no-sync", "python", "main.py"]
