FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

# Default to LiveKit dev mode; override at runtime if you prefer `console` or `start`.
CMD ["python", "-u", "src/main.py", "dev"]

