# Multi-stage build — one image, run as API or worker via command override.
FROM python:3.11-slim AS base
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

FROM base AS builder
COPY pyproject.toml README.md ./
COPY framework ./framework
RUN pip install --no-cache-dir ".[openai,anthropic,rag]"

FROM base AS runtime
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY . .
EXPOSE 8000
CMD ["uvicorn", "framework.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
