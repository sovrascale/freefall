FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    FREEFALL_PROVIDER=openai-compatible:claude-all \
    FREEFALL_DECIDER=local \
    FREEFALL_OPENAI_COMPATIBLE_BASE_URL=https://router.sovrascale.com/v1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY scripts/cloud_server.py ./scripts/cloud_server.py

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir .

EXPOSE 8080

CMD ["python", "scripts/cloud_server.py"]
