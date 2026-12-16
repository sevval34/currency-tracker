# Image for the Python backend.
# The same image runs two services (see docker-compose.yml):
#   - api:       uvicorn app.api:app
#   - collector: python -m app.collector

FROM python:3.13-slim

# Don't write .pyc files, and print logs immediately instead of buffering them
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first. Docker caches this layer, so it is only rebuilt
# when requirements.txt changes, not on every code change.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Then copy the code
COPY app ./app

# Don't run as root inside the container
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# Default command; docker-compose.yml overrides it for the collector
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
