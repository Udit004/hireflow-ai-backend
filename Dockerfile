
FROM python:3.11-slim

# Python runtime settings
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Create a non-root application user
RUN groupadd --system appuser && \
    useradd --system --gid appuser --create-home appuser

# Install Python dependencies separately for better build caching
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY --chown=appuser:appuser app/ ./app/

# Firebase credentials will be mounted here by Kubernetes
RUN mkdir -p /app/firebase && \
    chown appuser:appuser /app/firebase

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]