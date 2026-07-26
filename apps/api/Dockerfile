# syntax=docker/dockerfile:1

# ---- Base -------------------------------------------------------------------
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# ---- Dependencies -------------------------------------------------------------
# Installing dependencies before copying app code means this layer is cached
# across rebuilds that only touch application source, not dependencies.
FROM base AS deps
WORKDIR /build
COPY pyproject.toml ./
# A minimal package stub so `pip install -e .` can resolve project metadata
# without the full source tree present yet — keeps this layer cacheable.
RUN mkdir -p app && touch app/__init__.py
RUN pip install --no-cache-dir -e .

# ---- Runtime ------------------------------------------------------------------
FROM base AS runtime
WORKDIR /app

RUN groupadd --system app && useradd --system --gid app --no-create-home app

COPY --from=deps /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin
COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./
COPY pyproject.toml ./
RUN chown -R app:app /app
USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=3)" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
