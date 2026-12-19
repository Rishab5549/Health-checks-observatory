FROM python:3.14-slim AS builder

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_PYTHON_DOWNLOADS=0
ENV UV_LINK_MODE=copy

COPY backend/pyproject.toml backend/uv.lock ./

RUN uv sync --frozen --no-dev --no-install-project

#######################
#Stage 2 : runtime
#######################

FROM python:3.14-slim AS runtime

WORKDIR /app

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV DB_PATH="/data/monitoring.db"

COPY --from=builder /app/.venv /app/.venv
COPY backend/main.py ./main.py
RUN mkdir -p /data

EXPOSE 8000

CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000"] 
