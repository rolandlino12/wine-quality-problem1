# Production Dockerfile for Wine Quality Predictor (Flask + Gunicorn)
# Matches the training Python version (3.13.18). If python:3.13.18-slim is
# unavailable on your registry mirror, replace with python:3.13-slim.
FROM python:3.13.18-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000

WORKDIR /app

# Create a non-root user for running the application
RUN adduser --disabled-password --gecos "" appuser

# Install Python dependencies first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only runtime application files and the trained model
COPY app.py model.pkl ./
COPY templates ./templates
COPY static ./static

RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

# Bind to 0.0.0.0 and honor Heroku's dynamically assigned $PORT (defaulting to 8000 locally)
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-8000} --workers 2 --threads 2 --timeout 120 app:app"]
