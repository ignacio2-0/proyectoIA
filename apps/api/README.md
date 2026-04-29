# apps/api

Backend FastAPI de travelguia.

## Requisitos

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) para gestionar entorno y dependencias.

## Arranque local

```bash
cd apps/api
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

Healthcheck:

```bash
curl http://localhost:8000/health
# {"status":"ok","service":"travelguia-api","version":"0.0.0"}
```

## Calidad

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy app
uv run pytest
```
