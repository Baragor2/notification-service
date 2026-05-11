FROM python:3.12-alpine AS builder

ENV UV_PROJECT_ENVIRONMENT=/usr/local \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1

WORKDIR /app

RUN apk add --no-cache gcc musl-dev libpq-dev

COPY --from=ghcr.io/astral-sh/uv:0.9.8 /uv /usr/local/bin/uv

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

FROM builder AS builder-test
RUN uv sync --frozen --no-install-project


FROM python:3.12-alpine AS test

RUN apk add --no-cache libpq

WORKDIR /app

COPY --from=builder-test /usr/local /usr/local
COPY . .

CMD ["python", "-m", "pytest"]

FROM python:3.12-alpine AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apk add --no-cache libpq && \
    adduser -D -u 1000 appuser

WORKDIR /app

COPY --from=builder /usr/local /usr/local
COPY --chown=appuser:appuser . .

RUN chmod +x entrypoint.sh

USER appuser

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
CMD ["gunicorn", "-b", "0.0.0.0:8000", "-w", "2", "--timeout", "120", "--access-logfile", "-", "wsgi:app"]
