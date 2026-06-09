# AI Time Matrix - Dockerfile
# Build:   docker build -t ai-time-matrix .
# Run:     docker run -d -p 8080:8080 -v ./data:/app/data ai-time-matrix

FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY event_store.py app.py ./
COPY static ./static
COPY data ./data

EXPOSE 8080

CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "app:app"]
