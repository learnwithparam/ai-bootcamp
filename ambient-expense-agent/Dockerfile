FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-group deploy
COPY expense_agent/ ./expense_agent/
EXPOSE 8080
CMD ["uv", "run", "--no-sync", "python", "-m", "expense_agent.fast_api_app"]
