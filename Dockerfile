# Lightweight production multi-stage build for KazaAI Bilingual Triage
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose port and run Gunicorn WSGI server
EXPOSE 5000
CMD gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 30
