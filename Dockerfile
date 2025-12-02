FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim AS base

WORKDIR /backend-fastapi

ENV PATH="/root/.cargo/bin:${PATH}"
ENV PATH="/root/.local/bin:${PATH}"
ENV UV_HTTP_TIMEOUT=120

COPY pyproject.toml pyproject.toml

RUN uv sync --no-default-groups --group test

COPY ./src/backend_fastapi ./src/backend_fastapi
COPY ./certificates ./certificates
