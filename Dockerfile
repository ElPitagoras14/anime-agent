# Stage 1: Instalar dependencias
FROM python:3.13-slim AS deps

WORKDIR /app
RUN pip install uv

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev

# Stage 2: Build final
FROM python:3.13-slim AS runner

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

COPY --from=deps /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && curl -fsS https://dl.brave.com/install.sh | sh \
    && rm -rf /var/lib/apt/lists/*

COPY src/ ./src/
COPY src/chainlit.md ./chainlit.md
COPY src/.chainlit ./.chainlit
COPY src/public/ ./public/
COPY data/ ./data/

EXPOSE 8000
CMD ["chainlit", "run", "src/app.py", "--host", "0.0.0.0", "--port", "8000"]